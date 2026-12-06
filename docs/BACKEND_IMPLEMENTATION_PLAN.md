# ATS Resume Analyzer — Backend Implementation Plan (4 Phases · 10 Chunks · 30 Commits)

Based on [BACKEND_CASE_STUDY.md](./BACKEND_CASE_STUDY.md). The tech stack, folder structure, scoring rules and 10 chunks are unchanged. Each chunk is split into smaller commits.

---

## Overview

| Phase | Chunks | Focus | Commits |
| :--- | :--- | :--- | :---: |
| **Phase 1 — Foundation** | 1, 2, 3 | Skeleton, configs, schemas, parsing, sections | **8** |
| **Phase 2 — Extraction** | 4, 5 | Skill taxonomy, resume extractors, JD analyzer, `/parse` | **7** |
| | | **Phases 1 + 2 subtotal** | **15** |
| **Phase 3 — Intelligence** | 6, 7, 8 | Hybrid matching, ATS checker, scorer, suggestions, LLM rewriter | **9** |
| **Phase 4 — Integration & Proof** | 9, 10 | `/analyze`, `/rank`, frontend wiring, evaluation, Docker, CI | **6** |
| | | **Phases 3 + 4 subtotal** | **15** |
| | | **Total** | **30** |

### Rules for Every Commit
1. Each commit ships **code + its tests** together.
2. `pytest` must pass before every push (from Commit 3 onward).
3. Conventional commit messages (`feat`, `test`, `chore`, `ci`).
4. One commit = one push to `origin/main`.

---

## Phase 1 — Foundation (Chunks 1–3 · 8 Commits)

### Chunk 1 — Backend Skeleton, Configs & Pydantic Schemas (3 commits)

| # | Commit Message | Files | What Gets Built | Verify |
| :---: | :--- | :--- | :--- | :--- |
| **1** | `chore(backend): add pinned dependencies and env template` | `requirements.txt`, `.env.example` | All Step 1 libraries pinned (FastAPI, Pydantic v2, PyYAML, PyMuPDF, pdfplumber, python-docx, spaCy, RapidFuzz, python-dateutil, rank-bm25, scikit-learn, sentence-transformers, pytest, httpx); `.env` keys for `LLM_PROVIDER` + Groq / Gemini / OpenAI / Anthropic | `pip install -r requirements.txt` |
| **2** | `feat(backend): add weights and ATS rules YAML with config loader` | `config/weights.yaml`, `config/ats_rules.yaml`, `app/core/config.py` | `BAAI/bge-small-en-v1.5` model name, `35/25/20/15/5` weights, seniority tiers; 9 format rules with severities & penalties; cached YAML + `.env` loader | Config loads, weights sum to 100 |
| **3** | `feat(backend): add Pydantic schemas and FastAPI health endpoint` | `app/models/schemas.py`, `app/main.py`, `app/api/routes.py`, `tests/test_health.py` | Stage contracts + API response models; FastAPI app with CORS; `GET /health` | `pytest tests/test_health.py` |

### Chunk 2 — PDF & DOCX Parser + Layout Risk Inspector (3 commits)

| # | Commit Message | Files | What Gets Built | Verify |
| :---: | :--- | :--- | :--- | :--- |
| **4** | `feat(parsing): add PyMuPDF PDF extractor with pdfplumber fallback` | `app/parsing/pdf.py`, `tests/test_parsing.py` | Text blocks + bounding boxes, fonts, page count; `pdfplumber` fallback text + table detection | `pytest tests/test_parsing.py` |
| **5** | `feat(parsing): add python-docx extractor with page estimation` | `app/parsing/docx.py`, `tests/test_parsing.py` | Paragraphs, tables, header/footer text, page-break count + word-count fallback | `pytest tests/test_parsing.py` |
| **6** | `feat(parsing): add layout risk inspector for columns, scans and headers` | `app/parsing/layout.py`, `tests/test_parsing.py` | Multi-column detection, scanned-PDF check, header/footer separation, contact presence (body vs header), fonts/icons flags | `pytest tests/test_parsing.py` |

### Chunk 3 — Section Detector (2 commits)

| # | Commit Message | Files | What Gets Built | Verify |
| :---: | :--- | :--- | :--- | :--- |
| **7** | `feat(sections): add heading dictionary and section splitter` | `app/sections/detector.py`, `tests/test_sections.py` | Canonical headings for 7 sections; splits text into section blocks | `pytest tests/test_sections.py` |
| **8** | `feat(sections): add RapidFuzz fuzzy headings and missing-section flags` | `app/sections/detector.py`, `tests/test_sections.py` | `token_sort_ratio >= 85` matching; flags missing / non-standard headings (e.g. "My Journey") | `pytest tests/test_sections.py` |

---

## Phase 2 — Extraction (Chunks 4–5 · 7 Commits)

### Chunk 4 — Skill Taxonomy & Resume Entity Extractors (4 commits)

| # | Commit Message | Files | What Gets Built | Verify |
| :---: | :--- | :--- | :--- | :--- |
| **9** | `feat(data): add skill taxonomy with canonical names and aliases` | `data/taxonomy/skills.json` | ~500+ ESCO + tech skills with aliases (`JS` → JavaScript, `sklearn` → scikit-learn) and categories | JSON validates, no duplicate aliases |
| **10** | `feat(extraction): add spaCy PhraseMatcher skill extractor` | `app/extraction/skills.py`, `tests/test_extraction.py` | Token-safe matching (Java ≠ JavaScript), alias → canonical normalization | `pytest tests/test_extraction.py` |
| **11** | `feat(extraction): add overlap-safe experience calculator` | `app/extraction/experience.py`, `tests/test_extraction.py` | `python-dateutil` date ranges from the Experience section only, "Present" handling, interval merging, date-format tracking | `pytest tests/test_extraction.py` |
| **12** | `feat(extraction): add job title and education extractors` | `app/extraction/titles.py`, `app/extraction/education.py`, `tests/test_extraction.py` | Most recent / relevant role title; degree level (PhD/MS/BS) + field | `pytest tests/test_extraction.py` |

### Chunk 5 — Dynamic JD Analyzer & `POST /api/v1/parse` (3 commits)

| # | Commit Message | Files | What Gets Built | Verify |
| :---: | :--- | :--- | :--- | :--- |
| **13** | `feat(extraction): add JD required and preferred skill split` | `app/extraction/jd.py`, `tests/test_jd_and_parse.py` | Cue-phrase split ("must have", "required" vs "nice to have", "preferred"); target role title & degree | `pytest tests/test_jd_and_parse.py` |
| **14** | `feat(extraction): add 3-priority dynamic JD seniority resolver` | `app/extraction/jd.py`, `tests/test_jd_and_parse.py` | Priority 1 exact years → Priority 2 tier keywords (Internship / Fresher / Junior / Mid-Entry / Mid-Level / Senior) → Priority 3 fallback; outputs `years_required` + `max_pages` | `pytest tests/test_jd_and_parse.py` |
| **15** | `feat(api): add POST /api/v1/parse endpoint` | `app/api/routes.py`, `tests/test_jd_and_parse.py` | 5 MB / file-type validation in memory; returns text, layout flags, sections, entities | `pytest` (full suite) |

**✅ Phases 1 + 2 complete — 15 commits.**

---

## Phase 3 — Intelligence (Chunks 6–8 · 9 Commits)

### Chunk 6 — 3-Layer Hybrid Matching Engine (3 commits)

| # | Commit Message | Files | What Gets Built | Verify |
| :---: | :--- | :--- | :--- | :--- |
| **16** | `feat(matching): add BM25 and TF-IDF lexical similarity` | `app/matching/lexical.py`, `tests/test_matching.py` | Normalized TF-IDF cosine + BM25 score (`S_lex`) | `pytest tests/test_matching.py` |
| **17** | `feat(matching): add cached BGE semantic similarity engine` | `app/matching/semantic.py`, `app/main.py`, `tests/test_matching.py` | Model loaded once at startup; section-level cosine (`S_sem`) | `pytest tests/test_matching.py` |
| **18** | `feat(matching): add skill coverage with semantic partial credit` | `app/matching/coverage.py`, `tests/test_matching.py` | Exact/alias = 1.0, cosine > 0.80 = 0.5; matched / partial / missing lists | `pytest tests/test_matching.py` |

### Chunk 7 — ATS Format Checker & Weighted Scorer (3 commits)

| # | Commit Message | Files | What Gets Built | Verify |
| :---: | :--- | :--- | :--- | :--- |
| **19** | `feat(ats): add layout and contact format rules` | `app/ats/checker.py`, `tests/test_ats_and_scorer.py` | Scanned PDF, multi-column, tables, header/footer contact, missing sections, missing contact links | `pytest tests/test_ats_and_scorer.py` |
| **20** | `feat(ats): add date, font and dynamic page-length rules` | `app/ats/checker.py`, `tests/test_ats_and_scorer.py` | Inconsistent dates, unusual fonts/icons, page count vs dynamic JD `max_pages` | `pytest tests/test_ats_and_scorer.py` |
| **21** | `feat(scoring): add config-driven 100-point rubric scorer` | `app/scoring/scorer.py`, `tests/test_ats_and_scorer.py` | Skills 35 + Semantic 25 + Format 20 + Experience 15 + Education 5, with full breakdown | `pytest tests/test_ats_and_scorer.py` |

### Chunk 8 — Rule-Based Suggestions & Multi-LLM Bullet Rewriter (3 commits)

| # | Commit Message | Files | What Gets Built | Verify |
| :---: | :--- | :--- | :--- | :--- |
| **22** | `feat(suggestions): add rule-based fixes ranked by recoverable points` | `app/suggestions/rules.py`, `tests/test_suggestions.py` | Missing skills, keyword gaps, weak bullets, format fixes sorted by `points_recoverable` | `pytest tests/test_suggestions.py` |
| **23** | `feat(suggestions): add Groq, Gemini, OpenAI and Anthropic rewriter adapter` | `app/suggestions/llm_rewriter.py`, `tests/test_suggestions.py` | Provider selected from `.env`; strict no-fabrication prompt | `pytest tests/test_suggestions.py` (mocked providers) |
| **24** | `feat(suggestions): add fabrication guardrail and rule-based fallback` | `app/suggestions/llm_rewriter.py`, `tests/test_suggestions.py` | Post-check rejects new skills / invented numbers; fallback rewrites when no key or on timeout | `pytest tests/test_suggestions.py` |

---

## Phase 4 — Integration & Proof (Chunks 9–10 · 6 Commits)

### Chunk 9 — `/analyze` & `/rank` + Live Frontend Wiring (3 commits)

| # | Commit Message | Files | What Gets Built | Verify |
| :---: | :--- | :--- | :--- | :--- |
| **25** | `feat(api): add POST /api/v1/analyze with resume preview` | `app/api/routes.py`, `tests/test_analyze_and_rank_api.py` | Full 7-stage pipeline; `overall_score`, `breakdown`, `suggestions`, `warnings`, `rewrites`, `resume_preview` | `pytest tests/test_analyze_and_rank_api.py` |
| **26** | `feat(api): add POST /api/v1/rank batch endpoint` | `app/api/routes.py`, `tests/test_analyze_and_rank_api.py` | Multiple resumes vs one JD; sorted leaderboard for `RankPage.jsx` | `pytest tests/test_analyze_and_rank_api.py` |
| **27** | `feat(frontend): connect React app to live FastAPI backend` | `frontend/vite.config.js`, `frontend/.env.example` | Vite dev proxy + `VITE_API_BASE_URL`; live upload works end-to-end | `pytest` + `npm run lint` + `npm run build` |

### Chunk 10 — Evaluation Suite, Dockerfile & GitHub Actions CI (3 commits)

| # | Commit Message | Files | What Gets Built | Verify |
| :---: | :--- | :--- | :--- | :--- |
| **28** | `feat(eval): add baselines and evaluation runner` | `evaluation/baselines.py`, `evaluation/run_eval.py` | TF-IDF, BM25, Embeddings-only vs Hybrid; Spearman ρ, Kendall τ, NDCG@5, skill F1 | Runs on sample eval data |
| **29** | `feat(eval): add bias and keyword-stuffing robustness tests` | `evaluation/bias_tests.py` | Name/gender swap (≤ 1 pt delta), section reorder, keyword stuffing | Runs on sample resumes |
| **30** | `ci(backend): add Dockerfile and backend pytest job` | `Dockerfile`, `.github/workflows/ci.yml` | Python 3.11 image with preloaded model; CI runs backend `pytest` next to frontend lint/build | Docker build + green CI |

**✅ Phases 3 + 4 complete — 15 commits. Backend done: 30 commits total.**

---

## Implementation Notes

- **Test fixtures:** `*.pdf` and `*.docx` are gitignored, so tests create sample resumes in memory (PyMuPDF and python-docx can generate them). No private resumes are committed.
- **Embedding model in tests:** Unit tests use a small fake embedder so CI doesn't download the ~130 MB BGE model on every run. The real model is checked once in the Docker build (Commit 30).
- **LLM in tests:** All 4 providers are mocked. No API keys are needed to run `pytest`.
- **Progress tracking:** After each phase, the full `pytest` suite must pass before the next phase starts.
