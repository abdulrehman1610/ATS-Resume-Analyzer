# ATS Resume Analyzer — Finalized 4-Step Backend Design & Case Study

AI Lab Project · BS Computer Science, 6th Semester · Superior University

---

## Step 1 — Backend Tech Stack

The backend is a modular **Python** NLP pipeline (not an LLM wrapper: scoring is 100% deterministic + ML/NLP math, processed in RAM `<= 5 MB` with zero resume storage/logging, targeting `< 5 s` without LLM and `< 12 s` with LLM).

### 1.1 Five-Layer Library Stack

#### 1. Core API & Configuration
- **Python (`3.11+` in Docker / compatible with local `Python 3.13`)** — Core language for the NLP/ML ecosystem.
- **FastAPI + Uvicorn** — Async REST server with automatic OpenAPI/Swagger docs (`/docs`) for testing and viva demos.
- **Pydantic v2 + PyYAML** — Typed schemas between every pipeline stage and config loading (`weights.yaml`, `ats_rules.yaml`).
- **python-multipart** — Streams uploaded PDF/DOCX files directly in memory (`<= 5 MB`).

#### 2. Document Parsing & Layout Detection
- **PyMuPDF (`pymupdf` / `fitz`)** — Primary PDF engine; extracts text **plus** bounding boxes (to detect 2-column layouts, headers/footers, fonts, page count, and scanned/image-only PDFs).
- **pdfplumber** — Fallback PDF text extractor and reliable table-structure detector.
- **python-docx** — Reads `.docx` body paragraphs, tables, and header/footer blocks.

#### 3. NLP & Entity Extraction
- **spaCy (`en_core_web_sm`)** — Runs `PhraseMatcher` / `EntityRuler` over our ESCO + custom tech skills JSON (`data/taxonomy/skills.json`) for fast, deterministic skill and title extraction.
- **RapidFuzz** — Fuzzy matching for section headings and close skill variations.
- **python-dateutil** — Parses resume date ranges (`Jan 2022 – Present`, `06/2021 - 08/2023`) to compute years of experience.

#### 4. Hybrid Matching & Optional LLM
- **rank-bm25 + scikit-learn** — Lexical matching (`BM25` and `TF-IDF` cosine similarity) + evaluation baselines.
- **sentence-transformers (CPU PyTorch)** — Generates dense embeddings for resume-vs-JD semantic similarity and `> 0.80` partial skill credit.
- **LLM Client *(optional, bullet rewriter only)*** — Multi-provider support for **Groq**, **Gemini**, **OpenAI**, and **Anthropic** (strictly for rewriting weak bullets, never used for scoring).

#### 5. Testing, Evaluation & Deployment
- **pytest + httpx** — Unit tests per module + FastAPI route tests.
- **pandas + scipy + matplotlib** — Offline evaluation suite (Spearman correlation, F1 score, bias tests, and charts for the lab report).
- **Docker + GitHub Actions** — Reproducible container for Hugging Face Spaces / Render deployment + CI checks.

---

### 1.2 Embedding Model vs. LLM & Locked Stack Decisions

- **Embedding Model (Used for Scoring):** Runs locally on CPU (100% free, no API key) and turns resume bullets, sections, and JD sentences into `384`-dimensional math vectors representing their **meaning**. Cosine similarity compares those vectors so equivalent concepts match even when exact keywords differ.
- **LLM (Used only for Rewriting):** Generates text via an external API to rewrite weak resume bullets. It **never** touches the ATS score.

| Feature | `all-MiniLM-L6-v2` | `BAAI/bge-small-en-v1.5` (Default) |
| :--- | :--- | :--- |
| **Origin** | Microsoft MiniLM distilled by Sentence-Transformers (6 layers, `22.7M` params) | Beijing Academy of AI (12 layers, `33.4M` params) |
| **Model Size** | **~80 MB** (smallest) | **~130 MB** |
| **Vector Size** | `384` dimensions | `384` dimensions |
| **CPU Speed** | Fastest (~1.5x faster than BGE) | Fast (still `< 1.5 s` per resume on CPU) |
| **Accuracy (MTEB)** | Good baseline (~56 MTEB score) | **Significantly stronger** (~62 MTEB score), sharper on technical skills & JDs |
| **Best Hosting Fit** | Tight `512 MB` RAM servers (e.g. Render Free) | Local + **Hugging Face Spaces** (free `16 GB` RAM Docker) |

#### Locked Step 1 Decisions:
1. **Embedding Model:** Keep the model name in `backend/config/weights.yaml` so we can swap anytime in one line, defaulting to **`BAAI/bge-small-en-v1.5`** (or `sentence-transformers/all-MiniLM-L6-v2` whenever the lightest download/RAM footprint is needed).
2. **Optional LLM Providers:** Support **Groq**, **Gemini**, **OpenAI**, and **Anthropic** via `.env` (`LLM_PROVIDER` + API key), with automatic rule-based fallback if no API key is configured.

---

## Step 2 — System Architecture & Folder Structure

### 2.1 How Data Flows Through the Backend

Every stage is an independent Python module connected by **Pydantic v2** data models (easy to unit-test, debug, and explain in viva):

1. **In-Memory Upload** -> FastAPI validates file type (`.pdf` / `.docx`) & size (`<= 5 MB`) in RAM (never saved permanently).
2. **`parsing/`** -> Extracts reading-order text + structural flags (`is_scanned`, `is_multi_column`, `has_tables`, `header_footer_text`, `fonts`, `page_count`, contact presence in body vs. header).
3. **`sections/`** -> Maps text into standard sections (`Summary`, `Experience`, `Education`, `Skills`, `Projects`, `Certifications`, `Achievements`) and flags non-standard/missing headings.
4. **`extraction/`** -> Runs on **both** Resume and JD:
   - Resume -> canonical skills (via `skills.json` + spaCy), job titles, years of experience, highest degree.
   - JD -> splits skills into **Required** vs **Preferred**, extracts target role title, degree, and resolves dynamic experience/seniority tier.
5. **`matching/`** -> Computes **Lexical** (BM25 + TF-IDF), **Semantic** (`bge-small-en-v1.5` embeddings cached once on server startup), and **Skill Coverage** (exact + alias + `> 0.80` semantic partial match).
6. **`ats/`** -> Checks the 9 format rules from `ats_rules.yaml` (including dynamic JD-based page limits) and calculates point deductions.
7. **`scoring/`** -> Combines everything using `weights.yaml` (`35` Skills + `25` Semantic + `20` Format + `15` Experience + `5` Education = `100`).
8. **`suggestions/`** -> Ranks actionable fixes by recoverable points + runs optional **Groq / Gemini / OpenAI / Anthropic** bullet rewriter (strictly locked to existing resume facts).

---

### 2.2 Locked Folder Structure (Option A — Dedicated `backend/` Folder)

```text
ATS-Resume-Analyzer/
├── frontend/                 # React + Vite UI (done)
├── backend/                  # Python FastAPI service
│   ├── app/
│   │   ├── main.py           # FastAPI app, CORS, startup model loader
│   │   ├── api/routes.py     # /health, /api/v1/parse, /api/v1/analyze, /api/v1/rank
│   │   ├── core/config.py    # Reads weights.yaml, ats_rules.yaml, .env
│   │   ├── models/schemas.py # Pydantic v2 stage & API schemas
│   │   ├── parsing/          # pdf.py, docx.py, layout.py
│   │   ├── sections/         # detector.py
│   │   ├── extraction/       # skills.py, titles.py, experience.py, education.py, jd.py
│   │   ├── matching/         # lexical.py, semantic.py, coverage.py
│   │   ├── ats/              # checker.py
│   │   ├── scoring/          # scorer.py
│   │   └── suggestions/      # rules.py, llm_rewriter.py (Groq/Gemini/OpenAI/Anthropic)
│   ├── config/               # weights.yaml, ats_rules.yaml
│   ├── data/                 # taxonomy/skills.json, eval/, raw/ (gitignored)
│   ├── evaluation/           # run_eval.py, baselines.py, bias_tests.py
│   ├── tests/                # pytest unit & endpoint suite
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── design/
└── docs/
```

---

## Step 3 — API Endpoints, Scoring Math & Dynamic ATS Rules

### 3.1 The 4 REST Endpoints (`backend/app/api/routes.py`)

1. **`GET /health`** — Returns `{ "status": "ok", "embedding_model": "...", "llm_provider": "..." }` so the frontend knows live FastAPI mode is active.
2. **`POST /api/v1/parse`** — Accepts a `resume` file (`<= 5 MB`) and returns raw extracted text, layout flags, detected sections, and extracted entities (for unit testing and showing individual pipeline stages during viva).
3. **`POST /api/v1/analyze`** — Accepts `resume` + `job_description` + `include_rewrites`:
   - Returns `overall_score`, 5-component `breakdown`, ranked `suggestions` (with `points_recoverable`), `warnings`, `rewrites`, and `resume_preview` (so `PaperResumeSheet.jsx` renders the user's real uploaded resume with highlighted matched skills & format warnings).
4. **`POST /api/v1/rank`** — Accepts multiple `resumes[]` + one `job_description` and returns the sorted leaderboard (`mode: "api"`, `candidates: [...]`) for `RankPage.jsx`.

---

### 3.2 Exact 100-Point Rubric (`backend/config/weights.yaml`)

| Component | Max Pts | How It Is Calculated |
| :--- | :---: | :--- |
| **1. Skill Coverage** | **35** | `75%` weight on **Required** JD skills + `25%` on **Preferred** skills (or `100%` Required if no Preferred skills exist). Exact/alias match = `1.0` credit; embedding near-match (`cosine > 0.80`) = `0.5` partial credit. |
| **2. Semantic Relevance** | **25** | Hybrid blend: `70%` dense embedding cosine (`BAAI/bge-small-en-v1.5` across Experience/Projects/Summary vs JD) + `30%` lexical similarity (BM25 + TF-IDF). |
| **3. ATS Format Compliance** | **20** | Starts at `20` and deducts rule penalties from `config/ats_rules.yaml` (floored at `0`). |
| **4. Experience & Title Fit** | **15** | `10 pts` for proportional years-of-experience ratio vs JD (`min(1.0, years_found / years_required) * 10` — e.g., `1.5 yrs` on CV vs `2.0 yrs` in JD = `7.5 / 10 pts`) + `5 pts` for role/title similarity. |
| **5. Education Fit** | **5** | Compares parsed degree level & field (`BS / MS / PhD`) against JD requirement (if JD specifies no degree, awards full `5/5`). |

---

### 3.3 The 9 Deterministic ATS Format Penalties (`backend/config/ats_rules.yaml`)

| Rule | Severity | Default Penalty |
| :--- | :---: | :---: |
| Scanned / image-only PDF (almost no extractable text) | `Critical` | **-15 pts** |
| Multi-column text layout detected | `High` | **-5 pts** |
| Content placed inside tables | `High` | **-5 pts** |
| Contact info trapped in PDF/DOCX running header/footer | `Medium` | **-3 pts** |
| Missing standard section headings (`Experience`, `Education`, `Skills`) | `Medium` | **-3 pts** |
| Missing email, phone, or LinkedIn URL | `Medium` | **-2 pts** |
| Inconsistent date formats across roles | `Low` | **-2 pts** |
| Unusual fonts or excessive decorative icons/symbols | `Low` | **-2 pts** |
| Resume page length exceeds **dynamic JD-based `max_pages`** | `Low` | **-2 pts** |

---

### 3.4 Locked Dynamic JD Experience & Page-Length Resolver (`app/extraction/jd.py`)

How resume pages and candidate experience are measured:
- **Page Count (`app/parsing/`):** Exact `len(pdf_doc)` on PDF; `<w:lastRenderedPageBreak>` / page-break XML tags on DOCX with word-count fallback (`~500–550 words/page`).
- **Candidate Work Experience (`app/extraction/experience.py`):** Scans **only** the `Experience` section (excluding `Education` dates), parses date ranges (`Present` = today), and **merges overlapping intervals** so concurrent internships/jobs are never double-counted.

How the JD sets `years_required` (for the 15-pt Experience score) and `max_pages` (for the -2 pt Format rule) in **3 priority steps**:

1. **Priority 1 — Exact Years Found in JD** (e.g., `"2+ years"`, `"3–5 years"`, `"6 years"`):
   - Takes the exact minimum year parsed from the JD (`years_required`) and sets `max_pages`:
     - `0 – 2 yrs` -> **1 page** max
     - `3 – 9 yrs` -> **2 pages** max
     - `10+ yrs` -> **3 pages** max

2. **Priority 2 — No Exact Years, Tier Keyword Found in JD:**

   | Detected JD Tier Keywords | Mapped `years_required` (for 15-pt Score) | Allowed `max_pages` (for Format Rule) |
   | :--- | :---: | :---: |
   | **Internship** (`intern`, `internship`, `trainee`) | `0.0 yrs` | **1 page** |
   | **Fresher / Entry** (`fresher`, `fresh graduate`, `entry-level`) | `0.0 yrs` | **1 page** |
   | **Junior** (`junior`, `jr.`, `associate`) | `1.0 yr` | **1 page** |
   | **Mid-Entry** (`mid-entry`, `1-3 level` / early career) | `2.0 yrs` | **2 pages** |
   | **Mid-Level** (`mid-level`, `intermediate`, `specialist`) | `3.0 yrs` | **2 pages** |
   | **Senior / Lead** (`senior`, `sr.`, `lead`, `manager`, `principal`, `architect`) | `6.0 yrs` (`10.0` for `principal`/`director`) | **2 pages** (`3 pages` for `principal`/`10+`) |

3. **Priority 3 — Fallback (Neither Mentioned):**
   - Defaults to `years_required = 0.0` (no unfair experience deduction) and `max_pages = 2`.

---

### 3.5 Guardrailed Multi-LLM Bullet Rewriter (`Groq / Gemini / OpenAI / Anthropic`)

- Detects weak bullets first using deterministic rules (weak starter verbs like *"Worked on"*, *"Helped with"*, *"Made"*, or missing outcome structure).
- Sends weak bullets + the candidate's **already-extracted skills & section text** to the active `.env` provider (`LLM_PROVIDER=groq|gemini|openai|anthropic`) with a strict **no-fabrication prompt** + post-validation check so no unmentioned tools or fake metrics slip in.
- Automatically falls back to deterministic action-verb rewrites if no API key is set.

---

## Step 4 — Backend Build Plan (10 GitHub Commit Chunks)

Each chunk follows the exact `backend/` tree from Step 2, has its own `pytest` verification, and is pushed as a separate commit to `main`:

1. **Chunk 1 — Backend Skeleton, Configs & Pydantic Schemas**
   - Create `backend/requirements.txt`, `.env.example`, `config/weights.yaml` (`BAAI/bge-small-en-v1.5` + rubric weights + seniority tiers), and `config/ats_rules.yaml`.
   - Build `app/core/config.py`, `app/models/schemas.py`, `app/main.py` (`GET /health` + CORS), and `tests/test_health.py`.

2. **Chunk 2 — PDF & DOCX Parser + Layout Risk Inspector (Stage 1)**
   - Build `app/parsing/pdf.py` (`PyMuPDF` + `pdfplumber` fallback), `app/parsing/docx.py` (`python-docx`), and `app/parsing/layout.py` (multi-column detection, tables, headers/footers, contact presence, scanned PDF check, fonts/icons, exact/estimated `page_count`) + `tests/test_parsing.py`.

3. **Chunk 3 — Section Detector (Stage 2)**
   - Build `app/sections/detector.py` (maps `Summary`, `Experience`, `Education`, `Skills`, `Projects`, `Certifications`, `Achievements` via dictionary + `rapidfuzz` fuzzy matching; flags missing/non-standard headings) + `tests/test_sections.py`.

4. **Chunk 4 — Skill Taxonomy & Resume Entity Extractors (Stage 3A)**
   - Create `data/taxonomy/skills.json` (~500+ ESCO/tech skills + aliases like `JS` -> `JavaScript`, `sklearn` -> `scikit-learn`).
   - Build `app/extraction/skills.py` (`spaCy PhraseMatcher`), `titles.py`, `experience.py` (overlap-safe date math), and `education.py` + `tests/test_extraction.py`.

5. **Chunk 5 — Dynamic JD Analyzer & `POST /api/v1/parse` (Stage 3B)**
   - Build `app/extraction/jd.py` (Required vs Preferred skill split + the **3-priority dynamic JD resolver**: exact years -> `Internship / Fresher / Junior / Mid-Entry / Mid-Level / Senior` -> fallback).
   - Wire `POST /api/v1/parse` in `app/api/routes.py` + `tests/test_jd_and_parse.py`.

6. **Chunk 6 — 3-Layer Hybrid Matching Engine (Stage 4)**
   - Build `app/matching/lexical.py` (`BM25` + `TF-IDF`), `semantic.py` (`BAAI/bge-small-en-v1.5` cached embeddings), and `coverage.py` (exact/alias + `> 0.80` semantic partial skill credit) + `tests/test_matching.py`.

7. **Chunk 7 — ATS Format Checker & Weighted Scorer (Stages 5 & 6)**
   - Build `app/ats/checker.py` (all 9 format rules + dynamic JD-tiered page limits) and `app/scoring/scorer.py` (`35 / 25 / 20 / 15 / 5` config-driven rubric) + `tests/test_ats_and_scorer.py`.

8. **Chunk 8 — Rule-Based Suggestions & Multi-LLM Bullet Rewriter (Stage 7)**
   - Build `app/suggestions/rules.py` (ranked by `points_recoverable`) and `app/suggestions/llm_rewriter.py` (**Groq / Gemini / OpenAI / Anthropic** adapter with no-fabrication guardrails + rule fallback) + `tests/test_suggestions.py`.

9. **Chunk 9 — `POST /api/v1/analyze` & `POST /api/v1/rank` + Live Frontend Wiring**
   - Wire full single-resume analysis (with live `resume_preview` for `PaperResumeSheet.jsx`) and batch resume ranking in `app/api/routes.py`, connect `frontend/` via Vite proxy / `VITE_API_BASE_URL`, and add `tests/test_analyze_and_rank_api.py`.

10. **Chunk 10 — Evaluation Suite, Dockerfile & GitHub Actions CI**
    - Build `backend/evaluation/` (`run_eval.py`, `baselines.py`, `bias_tests.py` for Spearman correlation, F1, and fairness tests), `backend/Dockerfile`, and update `.github/workflows/ci.yml` to run backend `pytest` alongside frontend checks.
