# ATS Resume Analyzer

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

## Current Repository Structure

```text
.
├── design.pen                # Pencil design system, reusable components, and app screens
├── index.html                # Desktop landing page HTML export
├── images/
│   ├── hero-bg.jpg           # Hero sky & clouds background
│   └── hero-hand-cutout.png  # Foreground hand-holding-resumes cutout
├── .gitattributes
├── .gitignore
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## Designed Screens (`design.pen`)

- **00 Design System & Reusable Components:** Color/radius/spacing/typography tokens, pill navigation, buttons, score breakdown rows, format issue rows, fix rows, skill rows, and paper resume sheet.
- **01 Landing (Desktop 1440 & Mobile 390):** Notched blue hero with layered knockout typography, format-check showcase, workflow overview, and privacy note (*files are processed in memory and deleted after analysis*).
- **03 Analyze:** PDF/DOCX upload drop zone (up to 5 MB), job description input, and sample workflow.
- **04 Results:** Overall score card, 5-component breakdown, annotated paper resume with red-pen notes, prioritized recoverable fixes, skill match list, and before/after rewrite suggestions.
- **05 Rank Resumes:** Multi-candidate comparison table with rank, file name, score, required skills matched, top gap, and format issues.

## License

This project is licensed under the [MIT License](LICENSE).
