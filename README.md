<div align="center">

<img src="frontend/public/logo.png" alt="ATS Resume Analyzer Logo" width="84" />

# ATS Resume Analyzer

**Explainable NLP & Rule-Based ATS Resume Scoring Engine — Every Point Explained, Never Guessed.**

[![Live Demo](https://img.shields.io/badge/Live_Demo-Vercel-0B0B0F?logo=vercel&logoColor=white)](https://ats-resume-analyzer-mocha.vercel.app)
[![API Status](https://img.shields.io/badge/API-Azure_Container_Apps-0078D4?logo=microsoftazure&logoColor=white)](https://ats-resume-analyzer-api.proudstone-4f4a421e.uaenorth.azurecontainerapps.io/health)
[![CI](https://github.com/abdulrehman1610/ATS-Resume-Analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/abdulrehman1610/ATS-Resume-Analyzer/actions/workflows/ci.yml)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](backend/requirements.txt)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.165-009688?logo=fastapi&logoColor=white)](backend/app/main.py)
[![React 19](https://img.shields.io/badge/React-19-2563EB?logo=react&logoColor=white)](frontend/package.json)
[![Tailwind CSS v4](https://img.shields.io/badge/Tailwind_CSS-v4-06B6D4?logo=tailwindcss&logoColor=white)](frontend/package.json)
[![License: MIT](https://img.shields.io/badge/License-MIT-0B0B0F.svg)](LICENSE)

*Upload a PDF or DOCX resume against any target job description to inspect exact skill matches, hybrid lexical + semantic alignment, seniority/experience fit, 9 deterministic ATS layout checks, ranked recoverable fixes, batch candidate rankings, and optional facts-only bullet rewrites.*

**[Launch Live App](https://ats-resume-analyzer-mocha.vercel.app)** · **[API Health Check](https://ats-resume-analyzer-api.proudstone-4f4a421e.uaenorth.azurecontainerapps.io/health)**

[Live Deployment](#live-deployment) · [Architecture](#architecture--7-stage-pipeline) · [100-Point Rubric](#100-point-explainable-rubric) · [Quick Start](#quick-start) · [API Reference](#api-reference) · [Evaluation & Fairness](#evaluation--fairness-suite) · [Security & Privacy](#security--privacy)

</div>

---

## Live Deployment

- **Web App (Vercel):** https://ats-resume-analyzer-mocha.vercel.app
- **FastAPI Backend (Azure Container Apps · UAE North):** https://ats-resume-analyzer-api.proudstone-4f4a421e.uaenorth.azurecontainerapps.io/health

> **Cold-start note:** The Azure Container App scales down to `0` replicas when idle to preserve student credits, so the first request after inactivity may take ~10–20 seconds while the preloaded `BAAI/bge-small-en-v1.5` container wakes up. Every subsequent request completes in ~1–3 seconds.

Both frontend and backend deploy automatically on push to `main`:
- **Frontend:** Auto-built and served globally by Vercel from `frontend/`.
- **Backend:** Built by [`.github/workflows/publish-backend.yml`](.github/workflows/publish-backend.yml), pushed to GitHub Container Registry (`ghcr.io`), and rolled out as an immutable revision to Azure Container Apps. See [`deploy/AZURE_DEPLOYMENT.md`](deploy/AZURE_DEPLOYMENT.md) for setup and demo warm-up commands.

---

## Why This Exists

Most online "ATS checkers" are black-box LLM prompt wrappers that return inconsistent numbers without explaining *why* a resume lost points. **ATS Resume Analyzer** takes the opposite approach:

- **Deterministic, config-driven scoring (`100 pts`):** Every score point traces back to verifiable taxonomy matches, hybrid BM25/TF-IDF + embedding cosine similarity, parsed experience/education evidence, and 9 hard layout rules configured in [`weights.yaml`](backend/config/weights.yaml) and [`ats_rules.yaml`](backend/config/ats_rules.yaml).
- **Zero-hallucination LLM guardrails:** The optional multi-provider bullet rewriter (Groq, Gemini, OpenAI, Anthropic) is strictly fact-locked — any rewrite that invents numbers, percentages, or unmentioned skills is rejected automatically and falls back to deterministic rule-based rewrites.
- **In-memory privacy by design:** Uploaded PDFs and DOCX files are parsed strictly from RAM (`BytesIO`), never written to disk, and discarded as soon as the response returns.
- **Single-resume audit & batch ranking:** Evaluate one resume in depth with an annotated paper-resume preview, or rank up to 25 resumes side-by-side against a single job description.

---

## Architecture & 7-Stage Pipeline

```mermaid
flowchart LR
    A["PDF / DOCX Upload\n(In-Memory BytesIO)"] --> B["Stage 1\nParsing & Layout\nPyMuPDF · pdfplumber · python-docx"]
    B --> C["Stage 2\nSection Detector\nHeader, Summary, Exp, Edu, Skills"]
    C --> D["Stage 3\nEntity & JD Extraction\nSkills Taxonomy · Dates · Titles · Degrees"]
    D --> E["Stage 4\nHybrid Matching\nExact/Alias · Semantic · BM25/TF-IDF"]
    B --> F["Stage 5\nATS Format Audit\n9 Deterministic Layout Rules"]
    E --> G["Stage 6\nExplainable Scorer\n100-Point Weighted Rubric"]
    F --> G
    G --> H["Stage 7\nRanked Fixes & Guardrailed Rewrites\nGroq / Gemini / OpenAI / Anthropic + Rule Fallback"]
```

---

## 100-Point Explainable Rubric

All weights are validated at FastAPI startup to sum strictly to **100** via [`backend/config/weights.yaml`](backend/config/weights.yaml):

| Component | Weight | Method & Signal Breakdown |
| --- | :---: | --- |
| **Skills Coverage** | **35 pts** | Required skills (`75%` share) + Preferred skills (`25%` share), with canonical alias normalization (`300+` taxonomy entries) and `0.5×` partial semantic credit (`cos ≥ 0.80`) |
| **Semantic Relevance** | **25 pts** | Hybrid `70%` dense embedding cosine (`BAAI/bge-small-en-v1.5`) + `30%` lexical similarity (BM25 / TF-IDF), section-weighted (`70%` Experience/Projects + `30%` Summary/Skills) |
| **ATS Format Compliance** | **20 pts** | Starts at `20` and deducts points across **9 deterministic parser rules** (floor `0`) |
| **Experience & Title Fit** | **15 pts** | `10 pts` dynamic years-of-experience match (3-priority JD seniority resolver: exact years → seniority keywords → fallback) + `5 pts` job title semantic fit |
| **Education Fit** | **5 pts** | Degree hierarchy matching (`PhD > Master's > Bachelor's > Associate > Diploma`) against JD requirements |

### 9 Deterministic ATS Format Rules (`20 pts`)

| Rule | Severity | Penalty | What It Catches |
| --- | :---: | :---: | --- |
| `scanned_pdf` | Critical | `-15` | Image-only / flattened PDFs with `< 80` selectable chars/page |
| `multi_column` | High | `-5` | Side-by-side columns that scramble left-to-right parser reading order |
| `tables_used` | High | `-5` | Resume content trapped inside PDF/DOCX layout tables |
| `header_footer_contact` | Medium | `-3` | Email/phone placed inside running headers/footers that legacy ATS skip |
| `missing_sections` | Medium | `-3` | Missing or non-standard core headings (`Experience`, `Education`, `Skills`) |
| `missing_contact_links` | Medium | `-2` | Missing email, phone number, or LinkedIn URL in document body |
| `inconsistent_dates` | Low | `-2` | Mixing incompatible date styles (e.g., `MM/YYYY` with `Mon YYYY`) |
| `unusual_fonts_icons` | Low | `-2` | Excessive decorative glyphs, icon fonts, or `> 5` distinct font families |
| `page_length_exceeded` | Low | `-2` | Exceeds dynamic target-role page budget (`1 pg` entry/junior, `2 pg` mid/senior, `3 pg` principal) |

---

## Frontend Screens & UI

Built with **React 19**, **Vite 8**, **Tailwind CSS v4**, and **Framer Motion**, featuring a full-width responsive layout (`390px` mobile through `2560px` wide displays), an adaptive notched blue hero with 4-layer knockout typography, a 3D Liquid Glass floating navbar, and a 3D ATS robot footer.

| Route | View | Highlights |
| --- | --- | --- |
| `/` | **Landing** | Viewport-fitting notched blue hero (`KNOW YOUR SCORE` knockout + hand cutout), ATS parser simulation card, workflow showcase, and 3D robot footer |
| `/analyze` | **Analyze Resume** | Drag-and-drop PDF/DOCX uploader (`≤ 5 MB`), job description input with word counter, 1-click sample loader, and optional bullet rewrite toggle |
| `/results` | **Score Report** | Animated `0–100` score card, 5-component breakdown bars, annotated paper resume preview, ranked recoverable fixes (`+pts`), skill match matrix, and before/after rewrites |
| `/rank` | **Batch Ranking** | Upload up to 25 resumes against one JD with sortable leaderboard, required skill coverage, layout flags, and side-by-side candidate drilldown |
| `/how-it-works` | **Methodology** | Transparent breakdown of the 7-stage pipeline, 100-point rubric, and all 9 ATS rules |
| `/evaluation` | **Evaluation** | Benchmark targets, 4-baseline comparison table, fairness/robustness protocols, and tracked failure modes |

> **Preview Fallback:** When `VITE_API_BASE_URL` is unset and no local FastAPI server is running on `:8000`, the frontend degrades gracefully into local preview/sample mode so every UI screen remains inspectable.

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Backend API** | Python 3.12+, FastAPI, Uvicorn, Pydantic v2, PyYAML, `httpx` |
| **Parsing & Layout** | PyMuPDF (`pymupdf`), `pdfplumber`, `python-docx` |
| **NLP & Matching** | `sentence-transformers` (`BAAI/bge-small-en-v1.5`), `scikit-learn`, `rank-bm25`, `rapidfuzz`, `spacy`, `python-dateutil`, `numpy` |
| **Optional LLM Rewriter** | Direct REST adapters for **Groq**, **Gemini**, **OpenAI**, and **Anthropic** (zero heavy SDK lock-in) |
| **Frontend** | React 19, Vite 8, Tailwind CSS v4, Framer Motion, React Router v7, Lucide Icons, `oxlint` |
| **Testing, Eval & CI** | `pytest` (`89` passing tests), `scipy` / `pandas` / `matplotlib`, Docker (CPU-only PyTorch), GitHub Actions |

---

## Quick Start

### 1. Backend (`FastAPI`)

```bash
cd backend
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

# Install CPU-only PyTorch first (saves ~2 GB vs CUDA wheels), then pinned requirements
pip install --index-url https://download.pytorch.org/whl/cpu torch
pip install -r requirements.txt

# Configure environment (optional LLM keys & model overrides)
cp .env.example .env

# Run API server on http://127.0.0.1:8000 (Swagger docs at /docs)
uvicorn app.main:app --reload --port 8000
```

> **First-Run Model Cache:** The default embedding model (`BAAI/bge-small-en-v1.5`, ~133 MB) downloads once from Hugging Face into your local cache (`~/.cache/huggingface/hub`) and is reused across all subsequent analyses. To use a lighter ~80 MB model, set `EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2` in `backend/.env` or edit `backend/config/weights.yaml`.

### 2. Frontend (`React + Vite`)

```bash
cd frontend
npm install

# Optional: point to a remote backend (local Vite dev already proxies /api and /health to :8000)
cp .env.example .env

npm run dev
```

Open **`http://localhost:5173`** in your browser.

### 3. Docker (Backend Container)

```bash
cd backend
docker build -t ats-resume-analyzer-api .
docker run -p 8000:8000 --env-file .env ats-resume-analyzer-api
```

---

## Optional LLM Bullet Rewriter Setup

Leave `LLM_PROVIDER=` empty in `backend/.env` to run 100% locally with zero API keys (deterministic rule-based action-verb rewriter). To enable live facts-only LLM rewrites, set **one** provider and its key:

```env
# Supported values: groq | gemini | openai | anthropic
LLM_PROVIDER=groq
GROQ_API_KEY=your_key_here
GROQ_MODEL=openai/gpt-oss-120b

# Or Gemini (sent via x-goog-api-key header, never in URL query params)
# LLM_PROVIDER=gemini
# GEMINI_API_KEY=your_key_here
# GEMINI_MODEL=gemini-3.5-flash-lite
```

Every LLM rewrite passes through `passes_fabrication_guardrail()` — any response introducing unmentioned numbers, percentages, or skills not already in the candidate's resume is automatically rejected and replaced by the deterministic fallback.

---

## API Reference

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Readiness check returning active embedding model, LLM configuration status, and rubric sum (`100`) |
| `POST` | `/api/v1/parse` | Run Stages 1–3 (`multipart/form-data`: `resume`, optional `job_description`) |
| `POST` | `/api/v1/analyze` | Run full Stages 1–7 (`multipart/form-data`: `resume`, `job_description`, `include_rewrites=true`) |
| `POST` | `/api/v1/rank` | Batch-score and rank up to `25` resumes (`multipart/form-data`: repeated `resumes`, `job_description`) |

Example `curl` call:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/analyze \
  -F "resume=@path/to/resume.pdf" \
  -F "job_description=Looking for a Junior Data Scientist skilled in Python, SQL, Pandas, scikit-learn, and Docker." \
  -F "include_rewrites=true"
```

---

## Testing, Evaluation & Fairness Suite

### Backend Unit & Integration Tests (`89` Tests)

```bash
cd backend
pytest -v
```

### Offline Benchmark & Fairness Checks

```bash
cd backend
# Compare TF-IDF, BM25, Embeddings-only, and Hybrid scorer (Spearman ρ, Kendall τ, NDCG@5)
python -m evaluation.run_eval --offline

# Counterfactual fairness & robustness tests (name/gender swap invariance Δ = 0, format degradation, keyword stuffing)
python -m evaluation.bias_tests --offline
```

### Frontend Lint & Production Build

```bash
cd frontend
npm run lint    # oxlint (0 warnings, 0 errors)
npm run build   # Vite 8 production bundle
```

GitHub Actions ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs frontend lint/build, the full backend `pytest` suite, and offline evaluation + fairness checks automatically on every push and PR to `main`.

---

## Security & Privacy

- **Zero disk persistence:** Uploaded resumes are bounded in memory (`max_upload_bytes + 1`) and closed immediately after parsing; `*.pdf`, `*.docx`, `.env*`, and `backend/data/raw/*` are gitignored.
- **No API keys in URLs or frontend bundles:** Gemini keys are transmitted via the `x-goog-api-key` HTTP header, all LLM keys remain strictly server-side, and non-root `appuser` (UID `1000`) runs the Docker container.
- **Production PII log protection:** Verbose `Before:` / `After:` bullet rewrite logs are gated strictly to `APP_ENV=development`; production logs record only non-PII operational metadata (`provider`, latency, guardrail status).
- **Prompt injection & fabrication defense:** Untrusted resume bullets, skills, and target titles are length-capped, stripped of control characters and angle brackets, wrapped in `<target_role>` / `<verified_skills>` / `<resume_bullet>` XML data tags, and verified post-generation against invented numbers or skills.

---

## Repository Structure

```text
.
├── .github/workflows/
│   ├── ci.yml                          # CI: frontend lint/build + backend pytest & fairness checks
│   └── publish-backend.yml             # CD: build backend image -> GHCR -> Azure Container Apps
├── deploy/
│   ├── azure-deploy.ps1                # Credit-safe Azure Container Apps provisioning script
│   └── AZURE_DEPLOYMENT.md             # Azure Student deployment & operations guide
├── backend/
│   ├── app/
│   │   ├── api/routes.py               # /health, /api/v1/parse, /api/v1/analyze, /api/v1/rank
│   │   ├── ats/checker.py              # 9 deterministic ATS format compliance rules
│   │   ├── core/config.py              # Pydantic settings & YAML config validators
│   │   ├── extraction/                 # Skills taxonomy, experience dates, titles, education, JD parser
│   │   ├── matching/                   # Exact/alias, BM25/TF-IDF lexical, sentence-transformer semantic
│   │   ├── models/schemas.py           # Strict Pydantic request/response contracts
│   │   ├── parsing/                    # In-memory PyMuPDF, pdfplumber, python-docx & layout inspector
│   │   ├── scoring/scorer.py           # 100-point explainable rubric engine
│   │   ├── sections/detector.py        # Resume section boundary & bullet parser
│   │   └── suggestions/                # Ranked recoverable fixes + guardrailed multi-LLM rewriter
│   ├── config/
│   │   ├── weights.yaml                # Embedding model, rubric weights, and dynamic seniority tiers
│   │   └── ats_rules.yaml              # 9 ATS layout rules, penalties, and thresholds
│   ├── data/taxonomy/                  # Canonical skills & alias dictionary
│   ├── evaluation/                     # Baselines, run_eval.py, and counterfactual bias_tests.py
│   ├── tests/                          # 89 unit, integration, and guardrail pytest tests
│   ├── Dockerfile                      # Non-root CPU-only production FastAPI container
│   ├── .env.example                    # Environment template (real .env is gitignored)
│   └── requirements.txt                # Pinned Python dependencies
├── frontend/
│   ├── public/images/                  # Optimized hero sky/hand cutouts & 3D footer robot asset
│   ├── src/
│   │   ├── components/                 # Layout (PillNav, PageShell, Footer), landing, ATS widgets, motion
│   │   ├── data/                       # Sample analyses, batch rank rows & methodology data
│   │   ├── pages/                      # /, /analyze, /results, /rank, /how-it-works, /evaluation
│   │   ├── services/api.js             # Live FastAPI client with graceful local preview fallback
│   │   └── styles/tokens.css           # Design tokens & theme variables
│   ├── .env.example
│   └── package.json
├── design/                             # Pencil design.pen system, static HTML exports & source assets
├── docs/
│   ├── PRD.md                          # Product Requirements Document & evaluation protocol
│   ├── BACKEND_CASE_STUDY.md           # Backend architecture & NLP design case study
│   └── BACKEND_IMPLEMENTATION_PLAN.md  # Phased implementation roadmap
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

---

## Documentation

- [**Azure Student Credit-Safe Deployment Guide**](deploy/AZURE_DEPLOYMENT.md) — Zero-waste Azure Container Apps + Vercel/Static Web Apps setup
- [**Product Requirements Document**](docs/PRD.md) — Goals, scoring formulas, UI specs, and evaluation criteria
- [**Backend Case Study**](docs/BACKEND_CASE_STUDY.md) — Deep dive into the 7-stage NLP architecture, trade-offs, and fairness testing
- [**Backend Implementation Plan**](docs/BACKEND_IMPLEMENTATION_PLAN.md) — Modular milestone breakdown
- [**Contributing Guide**](CONTRIBUTING.md) — Branching, commit conventions, and PR checklist

---

## License

Released under the [MIT License](LICENSE).
