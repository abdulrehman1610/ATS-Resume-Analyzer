"""Guardrailed bullet rewriter supporting Groq, Gemini, OpenAI, and Anthropic with rule fallback."""

from __future__ import annotations

import re

import httpx

from app.core.config import EnvSettings, get_env_settings
from app.models.schemas import BulletRewrite, SectionDetectionResult
from app.suggestions.rules import find_weak_bullets

SYSTEM_PROMPT = (
    "You are an expert ATS resume editor. Rewrite a single weak resume bullet point "
    "into a concise, strong, active-voice resume bullet. "
    "STRICT RULES: "
    "1) Use ONLY facts, tools, and responsibilities already present in the original bullet or verified skills list. "
    "2) NEVER invent percentages, numbers, user counts, revenue, or new technologies not stated by the candidate. "
    "3) Return ONLY the rewritten bullet sentence as plain text with no quotes, labels, or bullet symbols."
)

_PROVIDER_URLS = {
    "groq": "https://api.groq.com/openai/v1/chat/completions",
    "openai": "https://api.openai.com/openai/v1/chat/completions",
    "anthropic": "https://api.anthropic.com/v1/messages",
}

_CLEAN_PREFIX_RE = re.compile(r"^[\-\*•·\s\"'`]+")


def build_rewrite_prompt(
    bullet: str,
    allowed_skills: list[str],
    target_title: str = "",
) -> str:
    """Build a fact-locked user prompt for single-bullet rewriting."""
    skills_str = ", ".join(allowed_skills[:20]) if allowed_skills else "None listed"
    role_str = target_title.strip() or "target technical role"
    return (
        f"Target role: {role_str}\n"
        f"Candidate verified skills: {skills_str}\n"
        f"Original weak bullet: {bullet}\n\n"
        "Rewrite this bullet using a strong action verb while keeping 100% of the facts faithful "
        "to the original bullet. Do not add any new numbers or unmentioned tools."
    )


def _clean_llm_output(text: str) -> str:
    line = text.strip().splitlines()[0] if text.strip() else ""
    cleaned = _CLEAN_PREFIX_RE.sub("", line).strip(" \"'`")
    return re.sub(r"\s+", " ", cleaned).strip()


def call_llm_provider(
    provider: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    http_client: httpx.Client | None = None,
    timeout: float = 8.0,
) -> str:
    """Call Groq, Gemini, OpenAI, or Anthropic REST APIs and return rewritten text."""
    norm = provider.strip().lower()
    if norm not in {"groq", "gemini", "openai", "anthropic"}:
        raise ValueError(f"Unsupported LLM provider: {provider!r}")

    owns_client = http_client is None
    client = http_client or httpx.Client(timeout=timeout)

    try:
        if norm in {"groq", "openai"}:
            response = client.post(
                _PROVIDER_URLS[norm],
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "temperature": 0.2,
                    "max_tokens": 120,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                },
            )
            response.raise_for_status()
            data = response.json()
            raw = data["choices"][0]["message"]["content"]
            return _clean_llm_output(str(raw))

        if norm == "gemini":
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{model}:generateContent?key={api_key}"
            )
            response = client.post(
                url,
                headers={"Content-Type": "application/json"},
                json={
                    "systemInstruction": {"parts": [{"text": system_prompt}]},
                    "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                    "generationConfig": {"temperature": 0.2, "maxOutputTokens": 120},
                },
            )
            response.raise_for_status()
            data = response.json()
            raw = data["candidates"][0]["content"]["parts"][0]["text"]
            return _clean_llm_output(str(raw))

        # Anthropic Messages API
        response = client.post(
            _PROVIDER_URLS["anthropic"],
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "max_tokens": 120,
                "temperature": 0.2,
                "system": system_prompt,
                "messages": [{"role": "user", "content": user_prompt}],
            },
        )
        response.raise_for_status()
        data = response.json()
        raw = data["content"][0]["text"]
        return _clean_llm_output(str(raw))
    finally:
        if owns_client:
            client.close()


def rewrite_weak_bullets(
    sections: SectionDetectionResult,
    resume_skills: list[str],
    target_title: str = "",
    max_bullets: int = 3,
    env: EnvSettings | None = None,
    http_client: httpx.Client | None = None,
) -> list[BulletRewrite]:
    """Rewrite detected weak bullets via the active configured LLM provider."""
    weak_items = find_weak_bullets(sections, max_items=max_bullets)
    if not weak_items:
        return []

    settings = env or get_env_settings()
    provider, api_key, model = settings.get_active_llm()
    if not (provider and api_key and model):
        return []

    rewrites: list[BulletRewrite] = []
    for section_label, bullet, _ in weak_items:
        prompt = build_rewrite_prompt(bullet, resume_skills, target_title=target_title)
        try:
            rewritten = call_llm_provider(
                provider=provider,
                api_key=api_key,
                model=model,
                system_prompt=SYSTEM_PROMPT,
                user_prompt=prompt,
                http_client=http_client,
            )
        except Exception:
            continue

        if rewritten and rewritten.lower() != bullet.lower():
            rewrites.append(
                BulletRewrite(
                    section=section_label,
                    before=bullet,
                    after=rewritten,
                    note=(
                        f"Rewritten via {provider.title()} using only stated resume facts. "
                        "Review before using."
                    ),
                    provider=provider,
                )
            )

    return rewrites
