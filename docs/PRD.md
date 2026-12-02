# ATS Resume Analyzer — PRD

AI Lab Project · BS Computer Science, 6th Semester · Superior University

## 1. Overview

### Problem

Most job applications are first filtered by Applicant Tracking Systems (ATS). Candidates, especially fresh graduates, don't know why their resume gets rejected: missing skills, bad formatting that the ATS can't parse, or weak wording. Existing tools are either paid, opaque (a score with no reasoning) or just an LLM prompt wrapper.

### Solution

A web app that takes a resume (PDF/DOCX) and a job description, runs a real NLP pipeline (parsing, entity extraction, hybrid matching, format checks) and returns a **transparent, explainable ATS score** with concrete fixes.

### Goals

- Build a working end-to-end pipeline, not an LLM wrapper. The LLM is used only for optional bullet rewriting.
- Every score is explainable: the user sees exactly which skills matched, which are missing and which format issues cost points.
- Prove it works with a labeled evaluation set and baseline comparison.
- Deploy it publicly so it can be demoed from a link and added to CV/GitHub.

### Non-Goals

- No RAG or vector-database chat features.
- No user accounts, payments or resume storage (privacy-first: files are processed in memory and deleted).
- No claim of replicating any specific commercial ATS (Workday, Taleo, etc.). We check common ATS-compatibility rules.

### Success Metrics

| Metric | Target |
| --- | --- |
| Resume parse success (PDF + DOCX) | ≥ 95% on test set |
| Skill extraction F1 (50 annotated resumes) | ≥ 0.80 |
| Spearman correlation of score vs human ratings (100 pairs) | ≥ 0.65, and beats TF-IDF baseline |
| Name/gender swap score change (bias check) | ≤ 1 point average |
| End-to-end analysis latency | < 5 s without LLM, < 12 s with LLM |

## 2. Users and Use Cases

- **Job seeker / student**: uploads resume + pastes a JD, gets score, missing keywords, format warnings and rewrite suggestions.
- **Recruiter / HR (stretch)**: uploads several resumes against one JD and gets a ranked list.
- **Examiner / teacher (demo)**: sees the pipeline stages, evaluation results and explanations during viva.

## 3. Scope

### MVP (must ship)

1. Resume upload (PDF, DOCX) and JD text input
2. Text extraction and section detection
3. Skill, title, experience and education extraction
4. Hybrid match score (keyword + semantic)
5. ATS format compatibility checker
6. Final weighted score with full breakdown
7. Missing-keyword and fix suggestions
8. Web UI and public deployment
9. Evaluation report with baselines

### Stretch (only if time remains)

- LLM bullet-point rewriter with no-fabrication guardrail
- Batch ranking of multiple resumes against one JD
- Downloadable PDF report
- Bias/fairness report page
- Urdu/Roman Urdu keyword tolerance

## 4. Functional Requirements

### FR1 — Document Parsing

- Accept PDF and DOCX up to 5 MB.
- Extract text with PyMuPDF (primary) and pdfplumber (fallback); python-docx for DOCX.
- Detect layout risks while parsing: multi-column, tables, text boxes, images with no text, headers/footers.
- Detect scanned PDFs (almost no extractable text) and warn the user clearly.

### FR2 — Section Detection

- Identify sections via heading dictionary and fuzzy matching: Summary, Experience, Education, Skills, Projects, Certifications, Achievements.
- Flag missing standard sections and non-standard headings (e.g. "My Journey" instead of "Experience").

### FR3 — Information Extraction

- **Skills**: spaCy PhraseMatcher/EntityRuler on a skill taxonomy (ESCO + curated tech skills list with aliases, e.g. "JS" → "JavaScript", "sklearn" → "scikit-learn").
- **Job titles**, **years of experience** (date-range parsing and arithmetic), **education level and degree**.
- Same extractor runs on the JD, splitting skills into *required* vs *preferred* using cue phrases ("must have", "required", "nice to have", "preferred").

### FR4 — Matching Engine

Three layers, combined:

1. **Lexical**: BM25 / TF-IDF cosine between resume and JD.
2. **Semantic**: sentence-transformers embeddings (all-MiniLM-L6-v2 or bge-small-en-v1.5), cosine similarity at section level and bullet level.
3. **Skill coverage**: required-skill and preferred-skill coverage with alias normalization and semantic near-match (similarity > 0.80 counts as partial credit).

### FR5 — ATS Format Checker

Rule-based checks, each with severity and point penalty:

| Rule | Severity |
| --- | --- |
| Multi-column layout | High |
| Tables used for content | High |
| Text inside images / scanned PDF | Critical |
| Contact info in header/footer | Medium |
| Missing standard section headings | Medium |
| Non-standard or inconsistent date formats | Low |
| Unusual fonts or excessive special characters/icons | Low |
| Resume length (> 2 pages for < 10 yrs experience) | Low |
| Missing email/phone/LinkedIn | Medium |

### FR6 — Scoring

Final score out of 100:

| Component | Weight |
| --- | --- |
| Required + preferred skill coverage | 35 |
| Semantic relevance (resume vs JD) | 25 |
| Experience and title fit | 15 |
| Education fit | 5 |
| ATS format compliance | 20 |

Weights live in a config file so they can be tuned against the human-rated set (grid search or simple regression on the evaluation data).

### FR7 — Suggestions

- Rule-based: list missing required skills, keyword gaps, weak bullets (no action verb, no metric), format fixes ordered by points recoverable.
- Optional LLM: rewrite a weak bullet using **only facts present in the resume**. Output is clearly labeled as a suggestion. Never adds skills or experience the candidate didn't state.

### FR8 — Privacy

- Files processed in memory/temp storage and deleted after the response.
- No resume text is logged. Show a short privacy note in the UI.

## 5. System Architecture

```
[Upload resume + JD]
        |
   FastAPI backend
        |
  1. Parser  ->  raw text + layout flags
  2. Section detector
  3. Extractor (skills / titles / experience / education)
        |
  4. Matcher: BM25 + embeddings + skill coverage
  5. ATS format checker
        |
  6. Scorer (weighted, config-driven)
  7. Suggestion engine (rules, optional LLM)
        |
   JSON response  ->  UI (score, breakdown, fixes)
```

Each stage is an independent module with typed inputs/outputs (Pydantic models), so it can be unit-tested and evaluated separately.

## 6. Tech Stack

| Layer | Choice | Why |
| --- | --- | --- |
| Language | Python 3.11 | NLP ecosystem |
| API | FastAPI + Pydantic | Typed, fast, auto docs |
| Parsing | PyMuPDF, pdfplumber, python-docx | Reliable text + layout info |
| NLP | spaCy (en\_core\_web\_sm), rapidfuzz | Phrase matching, fuzzy headings |
| Embeddings | sentence-transformers (MiniLM / bge-small) | Small, CPU-friendly |
| Lexical | rank-bm25, scikit-learn TF-IDF | Baselines and hybrid |
| Skill taxonomy | ESCO + custom aliases JSON | Normalization |
| LLM (optional) | Gemini / Groq / OpenAI API | Bullet rewriting only |
| UI | Streamlit for MVP (Next.js + Tailwind if time allows) | Fast to ship |
| Evaluation | pandas, scipy, matplotlib | Spearman, F1, charts |
| Testing | pytest | Unit tests per module |
| Packaging/Deploy | Docker, Hugging Face Spaces or Render | Public demo link |
| Version control | GitHub with clean README, CI (GitHub Actions) | CV value |

## 7. API Design

**POST /api/v1/analyze** (multipart: `resume` file, `job_description` text)

Response (simplified):

```json
{
  "overall_score": 72,
  "breakdown": {
    "skills": {"score": 26, "max": 35, "matched": ["Python", "SQL"], "missing_required": ["Docker"], "missing_preferred": ["AWS"]},
    "semantic": {"score": 18, "max": 25},
    "experience": {"score": 10, "max": 15, "years_found": 2.5, "years_required": 3},
    "education": {"score": 5, "max": 5},
    "format": {"score": 13, "max": 20, "issues": [{"rule": "multi_column", "severity": "high", "penalty": 5}]}
  },
  "suggestions": [{"type": "missing_skill", "text": "Add Docker if you have used it", "points_recoverable": 4}],
  "warnings": ["No LinkedIn URL found"]
}
```

**POST /api/v1/parse** returns extracted text, sections and entities only (useful for debugging and evaluation).

**POST /api/v1/rank** (stretch) takes many resumes and one JD, returns a ranked list.

**GET /health** returns service status.

## 8. Data and Evaluation Plan

### Data sources

- Kaggle resume datasets (Resume Dataset by Livecareer, Kaggle resume corpora) for resume text
- Kaggle job postings datasets plus 30–50 manually collected JDs (Rozee.pk, LinkedIn, company career pages) for local relevance
- Team members' own and friends' resumes (with permission, anonymized) for real-world PDFs with messy layouts

### Labeled evaluation set

- **100 resume–JD pairs**, each rated 1–5 for fit by at least 2 humans (average the ratings; report inter-rater agreement).
- **50 resumes** with hand-annotated skills for extraction F1.
- **30 PDFs** with known layout problems for format-checker accuracy.

### Experiments to report

1. Baseline A: TF-IDF cosine only
2. Baseline B: BM25 only
3. Embeddings only
4. Hybrid (ours) with tuned weights Metrics: Spearman ρ, Kendall τ, NDCG@5 for ranking, skill extraction precision/recall/F1, parser success rate.

### Bias and robustness tests

- Swap names and gender-coded words, remove photos/personal details: score change should be \~0.
- Reorder sections and rephrase bullets: score should be stable for equivalent content.
- Keyword-stuffing test: show that stuffed invisible keywords don't inflate the semantic score.

### Error analysis

Include a section in the report listing the top failure cases (e.g. skill aliases missed, wrongly parsed two-column resumes) and what you would do next.

## 9. Folder Structure

```
ats-resume-analyzer/
├── README.md
├── pyproject.toml / requirements.txt
├── Dockerfile
├── .github/workflows/ci.yml
├── config/
│   ├── weights.yaml
│   └── ats_rules.yaml
├── data/
│   ├── taxonomy/skills.json
│   ├── raw/            # gitignored
│   └── eval/           # labeled pairs, annotations
├── app/
│   ├── main.py         # FastAPI entry
│   ├── api/routes.py
│   ├── core/config.py
│   ├── models/schemas.py
│   ├── parsing/        # pdf.py, docx.py, layout.py
│   ├── sections/detector.py
│   ├── extraction/     # skills.py, titles.py, experience.py, education.py
│   ├── matching/       # lexical.py, semantic.py, coverage.py
│   ├── ats/checker.py
│   ├── scoring/scorer.py
│   └── suggestions/    # rules.py, llm_rewriter.py
├── ui/streamlit_app.py
├── evaluation/
│   ├── run_eval.py
│   ├── baselines.py
│   ├── bias_tests.py
│   └── results/        # charts, tables
├── notebooks/          # EDA, experiments
├── tests/
└── docs/               # report, architecture diagram, slides
```

## 10. Team Plan

Four members, two builders, two supporters.

| Role | Owner | Responsibilities |
| --- | --- | --- |
| Builder A (ML/Backend) | Member 1 | Parsing, section detection, extraction, matching, evaluation scripts |
| Builder B (Product/Backend) | Member 2 | ATS checker, scorer, suggestions, FastAPI, UI, Docker, deployment |
| Supporter C (Data) | Member 3 | Collect resumes and JDs, create the 100-pair labeled set, annotate 50 resumes, write test PDFs |
| Supporter D (Docs) | Member 4 | Report, slides, architecture diagrams, README polish, demo script, second rater for the labeled set |

## 11. Task Breakdown and Timeline (4 Weeks)

### Week 1 — Foundations

- &#91;A\] Repo setup, FastAPI skeleton, Pydantic schemas
- &#91;A\] PDF/DOCX parsing with layout flags
- &#91;A\] Section detector
- &#91;B\] Skill taxonomy JSON with aliases (start with \~500 tech skills)
- &#91;C\] Start collecting 100+ resumes and 50+ JDs
- &#91;D\] Project proposal, README draft, architecture diagram

### Week 2 — Intelligence

- &#91;A\] Skill/title/experience/education extractors, JD required vs preferred split
- &#91;A\] Lexical + semantic matching and skill coverage
- &#91;B\] ATS format checker with rule config
- &#91;B\] Scorer with config-driven weights
- &#91;C\] Finish labeled pairs (first rater pass)
- &#91;D\] Second rater pass, start report skeleton

### Week 3 — Product

- &#91;B\] Suggestion engine (rule-based), optional LLM rewriter
- &#91;B\] Streamlit UI: upload, score gauge, breakdown, fixes
- &#91;B\] Dockerfile and first deployment
- &#91;A\] Unit tests, fix extraction bugs from real resumes
- &#91;C\] Build 30 layout-problem PDFs for checker testing
- &#91;D\] Screenshots, UI feedback from classmates

### Week 4 — Proof and Polish

- &#91;A\] Run evaluation: baselines vs hybrid, tune weights, bias tests, error analysis
- &#91;B\] Fix issues, performance pass, final deploy
- &#91;C\] Compile results tables and charts
- &#91;D\] Final report, slides, demo video, viva Q&A sheet
- &#91;All\] Dry-run presentation twice

## 12. Risks and Mitigations

| Risk | Mitigation |
| --- | --- |
| Two-column or designer resumes parse badly | Layout detection, reading-order heuristics, clear warning to user |
| Skill aliases missed | Alias dictionary plus fuzzy match, error analysis loop |
| Labeled data too small or biased | Two raters, mix of sources, report limitations honestly |
| LLM hallucinating achievements | Guardrail prompt, facts-only rewrites, labeled as suggestion, optional feature |
| Embedding model too heavy for free hosting | Use MiniLM/bge-small on CPU, cache the model, lazy load |
| Time runs short | MVP list is fixed; stretch items only after Week 3 demo works |
| Privacy concerns with real resumes | Anonymize test data, delete uploads after processing, no logging |

## 13. Deliverables Checklist

- [ ] Public GitHub repo with README, architecture diagram, setup instructions
- [ ] Deployed demo link
- [ ] Evaluation report with baseline comparison, charts and error analysis
- [ ] Labeled dataset (anonymized) and annotation guidelines
- [ ] Unit tests and passing CI badge
- [ ] Final report and slides
- [ ] 2–3 minute demo video

## 14. Viva Preparation

Be ready to answer:

- Why hybrid matching instead of an LLM score? (explainability, cost, speed, measurable evaluation)
- How do you know the score is good? (human-rated set, Spearman vs baselines)
- What are the failure cases? (two-column layouts, uncommon skill names)
- How did you handle bias? (identity-swap tests, no use of name/photo/gender)
- Where is AI used and where are rules used, and why?
- What would you do with more time? (fine-tuned extractor, larger dataset, ATS-specific parsers)

## 15. CV Bullets (Draft)

- Built an explainable ATS resume analyzer (FastAPI, spaCy, sentence-transformers) that scores resumes against job descriptions with a hybrid lexical + semantic model, outperforming a TF-IDF baseline by X% Spearman correlation on a 100-pair human-rated set.
- Designed a rule-based ATS compatibility checker detecting multi-column layouts, tables, scanned PDFs and non-standard headings, with severity-weighted scoring.
- Evaluated fairness via identity-swap tests and deployed the system with Docker and CI/CD.
