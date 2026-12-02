# Contributing to ATS Resume Analyzer

Thank you for contributing to **ATS Resume Analyzer**!

## Design & UI Principles

1. **Design Tokens First:** Keep colors, radii, 4px spacing, and typography aligned with the variables defined in `design/design.pen` and `frontend/src/styles/tokens.css` (`#F4F6FA` background, `#FFFFFF` surface, `#0B0B0F` ink, `#2563EB` brand blue, `#DC2626` penalty red, `#16A34A` success green).
2. **Explainable Scoring:** Never display a bare score without its component breakdown (`Skills 35`, `Semantic Relevance 25`, `Experience & Title Fit 15`, `Education 5`, `ATS Format 20`) and actionable fix reasons.
3. **Clean Copy:** Use sentence case, realistic sample data, and avoid emoji or filler placeholder text.
4. **In-Memory Processing & Privacy:** Resume uploads (PDF/DOCX up to 5 MB) must be processed in memory and discarded after analysis. Never commit real resumes (`*.pdf`, `*.docx`), `.env` secrets, or raw datasets (`data/raw/`).

## Pull Request Workflow

1. Create a feature branch from `main` (e.g., `feat/analyze-page` or `fix/format-checks`).
2. Keep commits focused and descriptive (`feat:`, `fix:`, `design:`, `docs:`, `chore:`).
3. Run `npm run lint` and `npm run build` inside `frontend/` before opening a pull request.
