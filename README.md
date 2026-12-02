# ATS Resume Analyzer

[![CI](https://github.com/abdulrehman1610/ATS-Resume-Analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/abdulrehman1610/ATS-Resume-Analyzer/actions/workflows/ci.yml)

Explainable ATS resume analyzer that scores a resume against a job description across a transparent 100-point rubric—highlighting exact skill matches, formatting deductions, recoverable fixes, and multi-resume rankings.

## Scoring Rubric (100 Points)

| Component | Max Points | What It Evaluates |
| --- | --- | --- |
| **Skills** | 35 | Required and preferred skill matches against the job description |
| **Semantic Relevance** | 25 | Contextual alignment between resume bullets and role responsibilities |
| **Experience & Title Fit** | 15 | Seniority, role relevance, and years of experience alignment |
| **Education** | 5 | Degree and academic qualification match |
| **ATS Format** | 20 | Parser readability checks (e.g., multi-column layout penalties, section structure) |

> Every score is shown with its point-by-point breakdown and recoverable fix suggestions—never as an unexplained number.

## Repository Structure

```text
.
├── .github/
│   └── workflows/ci.yml      # GitHub Actions CI (frontend lint & production build)
├── design/
│   ├── design.pen            # Pencil design system, reusable components, and app screens
│   ├── landing-export.html   # Static desktop landing export reference
│   ├── mobile-export.html    # Static mobile (390px) landing export reference
│   └── images/               # Design source hero assets
├── docs/
│   └── PRD.md                # Product Requirements Document & evaluation plan
├── frontend/                 # React 19 + Vite 8 + Tailwind CSS v4 web app
│   ├── public/images/        # Optimized 2K hero assets served by Vite
│   ├── src/
│   │   ├── components/       # Layout, UI primitives, ATS domain widgets, landing & motion
│   │   ├── data/             # Realistic sample analyses, batch rank rows & rubric metadata
│   │   ├── pages/            # Route views (/, /analyze, /results, /rank, /how-it-works, /evaluation)
│   │   ├── services/         # FastAPI client with local preview fallback
│   │   └── styles/           # CSS custom properties & theme tokens
│   └── .env.example          # Example environment config (real .env files are gitignored)
├── .gitattributes
├── .gitignore                # Ignores private data, resumes (*.pdf/*.docx), raw assets & local tooling
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## Frontend App (`frontend/`)

### Routes

| Route | Screen | Description |
| --- | --- | --- |
| `/` | Landing | Notched blue hero with 4-layer knockout headline, ATS parser view, workflow modes, and privacy note |
| `/analyze` | Analyze Resume | PDF/DOCX drop zone (max 5 MB), job description textarea, sample loader, and optional rewrite toggle |
| `/results` | Results | Overall score card, 5-component breakdown, annotated paper resume, recoverable fixes, skill matches, and facts-only rewrites |
| `/rank` | Rank Resumes | Batch multi-resume upload and sortable 8-candidate comparison table with per-row breakdown panel |
| `/how-it-works` | How Scoring Works | 7-stage NLP pipeline, 100-point rubric breakdown, and all 9 ATS format rules |
| `/evaluation` | Evaluation | PRD success metrics, 4-baseline comparison table, bias/robustness protocol, and error analysis |

### Running Locally

```bash
cd frontend
npm install
npm run dev
```

### Lint & Production Build

```bash
cd frontend
npm run lint
npm run build
```

To connect a running FastAPI backend (`POST /api/v1/analyze`, `POST /api/v1/rank`, `GET /health`), copy `frontend/.env.example` to `frontend/.env` and set `VITE_API_BASE_URL`. Without it, the frontend runs in local preview / sample mode.

## Privacy & Git Hygiene

- Candidate resumes (`*.pdf`, `*.docx`), raw datasets (`data/raw/`), secrets/env files (`.env*`), local raw assets (`raw-assets/`), and local agent tooling are excluded via `.gitignore`.
- See [docs/PRD.md](docs/PRD.md) for the full architecture, evaluation plan, and privacy requirements.

## License

This project is licensed under the [MIT License](LICENSE).
