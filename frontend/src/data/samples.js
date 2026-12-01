export const SAMPLE_ANALYSES = [
  {
    id: 'junior-ds',
    jobTitle: 'Junior Data Scientist',
    fileName: 'Amina_Tariq_Resume.pdf',
    overallScore: 72,
    heroCaption: 'Sample: Junior Data Scientist, score 72',
    heroSummary: 'Skills 26/35 · Relevance 18/25 · Format 13/20',
    heroBadgeSummary: 'Skills 26/35 · Format -5',
    heroPenaltyPill: '-5 · Two-column layout detected',
    mode: 'sample',
    jobDescription: `We are looking for a Junior Data Scientist to build predictive models, clean structured datasets, and deploy reproducible ML services.

Required skills:
- Strong Python, SQL, Pandas, NumPy, and scikit-learn
- Experience with PostgreSQL and Git version control
- Familiarity with Docker for containerized model deployment
- 2–3 years of analytics or ML project experience
- BS in Computer Science, Data Science, or related field

Preferred skills:
- Tableau or Power BI for stakeholder dashboards
- Cloud deployment experience with AWS (S3, EC2, or SageMaker)
- Experiment tracking with MLflow`,
    breakdown: {
      skills: {
        score: 26,
        max: 35,
        matched: ['Python', 'SQL', 'Pandas', 'NumPy', 'scikit-learn', 'PostgreSQL', 'Tableau', 'Git'],
        partial: [{ resumeTerm: 'Jupyter & GitHub Actions', jdTerm: 'MLflow', similarity: 0.81 }],
        missingRequired: ['Docker'],
        missingPreferred: ['AWS', 'MLflow'],
      },
      semantic: {
        score: 18,
        max: 25,
        lexicalCosine: 0.64,
        embeddingCosine: 0.78,
        note: 'Strong overlap on modeling and ETL; lighter coverage on production deployment.',
      },
      experience: {
        score: 10,
        max: 15,
        yearsFound: 2.0,
        yearsRequired: 3.0,
        titleFit: 'Data Analyst Intern -> Junior Data Scientist (close match)',
      },
      education: {
        score: 5,
        max: 5,
        degreeFound: 'BS Computer Science',
        degreeRequired: 'BS Computer Science or related',
      },
      format: {
        score: 13,
        max: 20,
        issues: [
          {
            rule: 'Multi-column layout in Skills section',
            severity: 'high',
            penalty: 5,
            detail:
              'Parser merged left and right skill columns into one flat line, breaking category grouping.',
          },
          {
            rule: 'Contact email placed inside PDF header box',
            severity: 'medium',
            penalty: 2,
            detail:
              'Some ATS extractors ignore running PDF headers and miss the candidate email address.',
          },
        ],
      },
    },
    fixes: [
      {
        points: 5,
        title: 'Convert two-column skills table to a single list',
        description: 'Restores parser reading order across all 14 skills.',
        category: 'Format',
      },
      {
        points: 4,
        title: 'Add Docker if you have containerized models or APIs',
        description: 'Docker is listed under required skills in the job description.',
        category: 'Missing required skill',
      },
      {
        points: 4,
        title: 'Quantify model performance and dataset scale in experience bullets',
        description: 'Raises semantic alignment on modeling impact without inventing metrics.',
        category: 'Semantic relevance',
      },
      {
        points: 3,
        title: 'Move email and LinkedIn link into the main document body',
        description: 'Prevents PDF header stripping and resolves missing LinkedIn warning.',
        category: 'Format',
      },
    ],
    warnings: ['No LinkedIn URL found in body text'],
    rewrites: [
      {
        section: 'Experience — Data Analyst Intern',
        before: 'Worked on churn prediction model using Python and cleaned data for the team.',
        after:
          'Built a customer churn classifier in Python (scikit-learn, Pandas) and automated SQL data cleaning pipelines across weekly reporting tables.',
        note: 'Uses only skills and responsibilities already stated in the resume. Review before using.',
      },
      {
        section: 'Projects — Sales Forecasting Dashboard',
        before: 'Made dashboards in Tableau and helped analyze sales trends.',
        after:
          'Developed interactive Tableau dashboards backed by PostgreSQL queries to surface monthly sales trends for internal review.',
        note: 'Replaces weak verb ("Made") with concrete action verb while preserving existing facts. Review before using.',
      },
    ],
    resumePreview: {
      candidateName: 'Amina Tariq',
      headline: 'Data Analyst & ML Graduate',
      location: 'Lahore, Pakistan',
      headerNote: {
        penalty: '-2',
        label: 'Email found in PDF header box — move into main body',
      },
      summary:
        'Computer science graduate with 2 years of internship and project experience building supervised ML models in Python, writing analytical SQL queries, and presenting metrics in Tableau.',
      formatPenalty: {
        badge: '-5 · Two-column layout',
        note: 'Two-column skills block detected: extracted stream merges across horizontal breaks.',
      },
      skills: [
        { name: 'Python', matched: true },
        { name: 'scikit-learn', matched: true },
        { name: 'Pandas', matched: true },
        { name: 'NumPy', matched: true },
        { name: 'SQL', matched: true },
        { name: 'PostgreSQL', matched: true },
        { name: 'Tableau', matched: true },
        { name: 'Git', matched: true },
        { name: 'Matplotlib', matched: false },
        { name: 'Excel', matched: false },
      ],
      experience: [
        {
          title: 'Data Analyst Intern',
          company: 'Crescent Retail Analytics',
          dates: 'Jun 2024 – May 2026',
          bullets: [
            {
              text: 'Worked on churn prediction model using Python and cleaned data for the team.',
              annotation: 'Weak verb · no metric',
            },
            {
              text: 'Wrote PostgreSQL queries joining transaction and customer tables for weekly reporting.',
            },
          ],
        },
      ],
      education: {
        degree: 'BS Computer Science',
        institution: 'Superior University, Lahore',
        year: '2022 – 2026',
      },
    },
  },
  {
    id: 'backend-py',
    jobTitle: 'Python Backend Engineer',
    fileName: 'Hamza_Khalid_CV.pdf',
    overallScore: 81,
    heroCaption: 'Sample: Python Backend Engineer, score 81',
    heroSummary: 'Skills 30/35 · Relevance 20/25 · Format 14/20',
    heroBadgeSummary: 'Skills 30/35 · Format -6',
    heroPenaltyPill: '-4 · Tables used for work history',
    mode: 'sample',
    jobDescription: `Seeking a Python Backend Engineer to build FastAPI microservices, manage PostgreSQL schemas, and run containerized deployments.

Required skills:
- Python, FastAPI, Pydantic, PostgreSQL, Docker, Git, REST APIs, pytest
- 2+ years of backend engineering experience

Preferred skills:
- Redis caching and GitHub Actions CI/CD`,
    breakdown: {
      skills: {
        score: 30,
        max: 35,
        matched: ['Python', 'FastAPI', 'Pydantic', 'PostgreSQL', 'Docker', 'Git', 'REST APIs'],
        partial: [{ resumeTerm: 'unittest', jdTerm: 'pytest', similarity: 0.84 }],
        missingRequired: ['pytest'],
        missingPreferred: ['Redis'],
      },
      semantic: {
        score: 20,
        max: 25,
        lexicalCosine: 0.72,
        embeddingCosine: 0.83,
        note: 'High alignment across REST API design, schema validation, and containerization.',
      },
      experience: {
        score: 12,
        max: 15,
        yearsFound: 2.5,
        yearsRequired: 2.0,
        titleFit: 'Junior Backend Developer -> Python Backend Engineer',
      },
      education: {
        score: 5,
        max: 5,
        degreeFound: 'BS Software Engineering',
        degreeRequired: 'BS Computer Science or Software Engineering',
      },
      format: {
        score: 14,
        max: 20,
        issues: [
          {
            rule: 'Tables used for experience dates and roles',
            severity: 'high',
            penalty: 4,
            detail: 'Layout tables split employer names from bullet lists during PDF text extraction.',
          },
          {
            rule: 'Inconsistent date formatting (05/2024 vs Jan 2025)',
            severity: 'low',
            penalty: 2,
            detail: 'Mixed numeric and text dates reduce date-range parser confidence.',
          },
        ],
      },
    },
    fixes: [
      {
        points: 4,
        title: 'Replace experience layout table with standard stacked headings',
        description: 'Keeps company names, roles, and dates adjacent in linear text order.',
        category: 'Format',
      },
      {
        points: 3,
        title: 'List pytest explicitly if used for API test suites',
        description: 'Currently only unittest appears; pytest is marked as required.',
        category: 'Missing required skill',
      },
      {
        points: 2,
        title: 'Standardize all employment dates to "Mon YYYY"',
        description: 'Improves experience-duration calculation accuracy.',
        category: 'Format',
      },
    ],
    warnings: [],
    rewrites: [
      {
        section: 'Experience — Junior Backend Developer',
        before: 'Responsible for FastAPI endpoints and PostgreSQL database queries.',
        after:
          'Designed and maintained typed FastAPI endpoints with Pydantic validation and indexed PostgreSQL queries packaged via Docker.',
        note: 'Uses only technologies present in the resume. Review before using.',
      },
    ],
    resumePreview: {
      candidateName: 'Hamza Khalid',
      headline: 'Python Backend Developer',
      location: 'Islamabad, Pakistan',
      headerNote: null,
      summary:
        'Backend developer focused on FastAPI services, PostgreSQL schema design, and Dockerized deployments with 2.5 years of production delivery.',
      formatPenalty: {
        badge: '-4 · Layout tables detected',
        note: 'Experience table splits role titles and date columns in extracted text.',
      },
      skills: [
        { name: 'Python', matched: true },
        { name: 'FastAPI', matched: true },
        { name: 'Pydantic', matched: true },
        { name: 'PostgreSQL', matched: true },
        { name: 'Docker', matched: true },
        { name: 'Git', matched: true },
        { name: 'GitHub Actions', matched: true },
        { name: 'unittest', matched: false },
      ],
      experience: [
        {
          title: 'Junior Backend Developer',
          company: 'NorthStar Cloud Systems',
          dates: '05/2024 – Present',
          bullets: [
            {
              text: 'Responsible for FastAPI endpoints and PostgreSQL database queries.',
              annotation: 'Passive phrasing',
            },
            {
              text: 'Containerized Python APIs with Docker and automated lint checks on GitHub Actions.',
            },
          ],
        },
      ],
      education: {
        degree: 'BS Software Engineering',
        institution: 'COMSATS University',
        year: '2020 – 2024',
      },
    },
  },
  {
    id: 'frontend-react',
    jobTitle: 'Frontend Developer (React)',
    fileName: 'Sana_Malik_Resume.docx',
    overallScore: 64,
    heroCaption: 'Sample: Frontend Developer (React), score 64',
    heroSummary: 'Skills 21/35 · Relevance 16/25 · Format 13/20',
    heroBadgeSummary: 'Skills 21/35 · Format -7',
    heroPenaltyPill: '-5 · Non-standard section heading',
    mode: 'sample',
    jobDescription: `Hiring a Frontend Developer to build accessible React interfaces with TypeScript, Tailwind CSS, and REST API integration.

Required skills:
- React, TypeScript, JavaScript, Tailwind CSS, HTML5, CSS3, Git
- Experience integrating REST APIs and automated frontend tests (Vitest or Jest)

Preferred skills:
- Vite, Figma-to-code workflows, accessibility auditing (WCAG)`,
    breakdown: {
      skills: {
        score: 21,
        max: 35,
        matched: ['React', 'JavaScript', 'Tailwind CSS', 'HTML5', 'CSS3', 'Git', 'Vite'],
        partial: [],
        missingRequired: ['TypeScript', 'Vitest / Jest'],
        missingPreferred: ['WCAG accessibility'],
      },
      semantic: {
        score: 16,
        max: 25,
        lexicalCosine: 0.58,
        embeddingCosine: 0.71,
        note: 'Solid UI build overlap; lacks explicit testing and API error-handling phrasing.',
      },
      experience: {
        score: 9,
        max: 15,
        yearsFound: 1.2,
        yearsRequired: 2.0,
        titleFit: 'Frontend Intern -> Frontend Developer (React)',
      },
      education: {
        score: 5,
        max: 5,
        degreeFound: 'BS Computer Science',
        degreeRequired: 'BS Computer Science or equivalent',
      },
      format: {
        score: 13,
        max: 20,
        issues: [
          {
            rule: 'Non-standard heading "My Journey" instead of "Experience"',
            severity: 'medium',
            penalty: 4,
            detail: 'Section detector had to fall back to fuzzy heuristics to locate work history.',
          },
          {
            rule: 'Missing phone number and LinkedIn profile URL',
            severity: 'medium',
            penalty: 3,
            detail: 'Contact block only includes an email address.',
          },
        ],
      },
    },
    fixes: [
      {
        points: 6,
        title: 'Include TypeScript and testing tools if used in projects',
        description: 'Both TypeScript and Vitest/Jest are listed as required qualifications.',
        category: 'Missing required skill',
      },
      {
        points: 4,
        title: 'Rename "My Journey" heading to "Experience"',
        description: 'Ensures standard ATS section parsers index work history reliably.',
        category: 'Format',
      },
      {
        points: 3,
        title: 'Add phone number and LinkedIn URL in the top contact block',
        description: 'Clears contact-completeness deduction.',
        category: 'Format',
      },
    ],
    warnings: ['Section heading "My Journey" is non-standard'],
    rewrites: [
      {
        section: 'Experience — Frontend Intern',
        before: 'Built pages in React and styled them using Tailwind.',
        after:
          'Implemented responsive React views with Tailwind CSS and connected REST API endpoints with loading and error states.',
        note: 'Grounded in stated internship responsibilities. Review before using.',
      },
    ],
    resumePreview: {
      candidateName: 'Sana Malik',
      headline: 'React Frontend Developer',
      location: 'Karachi, Pakistan',
      headerNote: {
        penalty: '-3',
        label: 'Phone and LinkedIn URL missing from contact block',
      },
      summary:
        'Frontend developer experienced with React, Vite, and Tailwind CSS, translating Figma layouts into clean responsive web applications.',
      formatPenalty: {
        badge: '-4 · Non-standard heading',
        note: 'Section "My Journey" should be renamed to "Experience" for ATS compatibility.',
      },
      skills: [
        { name: 'React', matched: true },
        { name: 'JavaScript', matched: true },
        { name: 'Tailwind CSS', matched: true },
        { name: 'HTML5', matched: true },
        { name: 'CSS3', matched: true },
        { name: 'Vite', matched: true },
        { name: 'Git', matched: true },
        { name: 'Figma', matched: false },
      ],
      experience: [
        {
          title: 'Frontend Intern',
          company: 'PixelCraft Studio',
          dates: 'Jan 2025 – Mar 2026',
          bullets: [
            {
              text: 'Built pages in React and styled them using Tailwind.',
              annotation: 'Vague scope',
            },
            {
              text: 'Translated Figma components into reusable React UI primitives.',
            },
          ],
        },
      ],
      education: {
        degree: 'BS Computer Science',
        institution: 'FAST-NUCES, Karachi',
        year: '2021 – 2025',
      },
    },
  },
]

export function getSampleById(id) {
  return SAMPLE_ANALYSES.find((item) => item.id === id) ?? SAMPLE_ANALYSES[0]
}
