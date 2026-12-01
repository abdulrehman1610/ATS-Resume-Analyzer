export const RUBRIC_COMPONENTS = [
  {
    name: 'Required & preferred skill coverage',
    weight: 35,
    method: 'spaCy PhraseMatcher + ESCO/alias taxonomy + semantic near-match (> 0.80 cosine)',
    example: 'Recognizes "JS" as "JavaScript" and "sklearn" as "scikit-learn", splitting JD skills into required vs preferred.',
  },
  {
    name: 'Semantic relevance (resume vs JD)',
    weight: 25,
    method: 'Hybrid BM25 / TF-IDF lexical similarity + MiniLM / bge-small embeddings',
    example: 'Computes section-level and bullet-level cosine similarity so paraphrased impact still scores fairly.',
  },
  {
    name: 'Experience & title fit',
    weight: 15,
    method: 'Date-range parser + job title normalization',
    example: 'Calculates total relevant years and compares candidate role progression against target seniority.',
  },
  {
    name: 'Education fit',
    weight: 5,
    method: 'Degree level & discipline extraction',
    example: 'Matches degree requirements (e.g., BS Computer Science, Data Science, or equivalent).',
  },
  {
    name: 'ATS format compliance',
    weight: 20,
    method: '9 deterministic layout & structure checks on PyMuPDF / pdfplumber / python-docx output',
    example: 'Deducts explicit points for multi-column layouts, tables, scanned PDFs, header-only contact info, and missing headings.',
  },
]

export const ATS_FORMAT_RULES = [
  { rule: 'Text inside images / scanned PDF', severity: 'Critical', penalty: 10 },
  { rule: 'Multi-column layout', severity: 'High', penalty: 5 },
  { rule: 'Tables used for content', severity: 'High', penalty: 4 },
  { rule: 'Contact info in header / footer', severity: 'Medium', penalty: 2 },
  { rule: 'Missing standard section headings', severity: 'Medium', penalty: 3 },
  { rule: 'Missing email / phone / LinkedIn', severity: 'Medium', penalty: 2 },
  { rule: 'Non-standard or inconsistent date formats', severity: 'Low', penalty: 2 },
  { rule: 'Unusual fonts or excessive special icons', severity: 'Low', penalty: 1 },
  { rule: 'Resume length (> 2 pages for < 10 yrs exp)', severity: 'Low', penalty: 1 },
]

export const PIPELINE_STAGES = [
  {
    step: '01',
    title: 'Document parsing',
    tech: 'PyMuPDF · pdfplumber · python-docx',
    detail: 'Extracts raw text stream plus layout metadata (columns, tables, text boxes, headers, scanned-page detection).',
  },
  {
    step: '02',
    title: 'Section detection',
    tech: 'Heading dictionary · rapidfuzz',
    detail: 'Segments Summary, Experience, Education, Skills, Projects, Certifications, and flags non-standard headings.',
  },
  {
    step: '03',
    title: 'Information extraction',
    tech: 'spaCy PhraseMatcher · ESCO taxonomy',
    detail: 'Normalizes skills with aliases, extracts titles, computes date-range experience, and splits JD required vs preferred cues.',
  },
  {
    step: '04',
    title: 'Hybrid matching engine',
    tech: 'rank-bm25 · TF-IDF · MiniLM / bge-small',
    detail: 'Combines lexical overlap, dense semantic similarity, and required/preferred skill coverage.',
  },
  {
    step: '05',
    title: 'ATS format checker',
    tech: 'Config-driven YAML rules',
    detail: 'Runs 9 transparent layout and readability rules, attaching severity and exact point penalties.',
  },
  {
    step: '06',
    title: 'Weighted scorer',
    tech: 'weights.yaml (100-point rubric)',
    detail: 'Aggregates all 5 components using tunable, config-driven weights validated on human ratings.',
  },
  {
    step: '07',
    title: 'Suggestion engine',
    tech: 'Deterministic rules · optional LLM rewriter',
    detail: 'Ranks fixes by recoverable points; optional facts-only bullet rewriter never fabricates skills or metrics.',
  },
]

export const EVALUATION_TARGETS = [
  { metric: 'Resume parse success (PDF + DOCX)', target: '>= 95%', scope: 'Test set incl. messy layouts' },
  { metric: 'Skill extraction F1', target: '>= 0.80', scope: '50 hand-annotated resumes' },
  { metric: 'Spearman correlation vs human ratings', target: '>= 0.65', scope: '100 resume–JD pairs (2 raters)' },
  { metric: 'Name / gender swap score delta', target: '<= 1.0 pt avg', scope: 'Identity-swap fairness check' },
  { metric: 'End-to-end latency', target: '< 5 s (no LLM)', scope: '< 12 s with optional LLM rewrite' },
]

export const BASELINE_EXPERIMENTS = [
  {
    id: 'baseline-tfidf',
    model: 'Baseline A — TF-IDF cosine only',
    spearman: null,
    kendall: null,
    ndcg5: null,
    status: 'Pending run_eval.py',
    notes: 'Pure bag-of-words lexical baseline; misses paraphrases and format risks.',
  },
  {
    id: 'baseline-bm25',
    model: 'Baseline B — BM25 only',
    spearman: null,
    kendall: null,
    ndcg5: null,
    status: 'Pending run_eval.py',
    notes: 'Term-frequency saturation improves keyword ranking over raw TF-IDF.',
  },
  {
    id: 'baseline-embed',
    model: 'Baseline C — Embeddings only (MiniLM)',
    spearman: null,
    kendall: null,
    ndcg5: null,
    status: 'Pending run_eval.py',
    notes: 'Captures semantic similarity but under-penalizes missing required tools or broken layouts.',
  },
  {
    id: 'ours-hybrid',
    model: 'Hybrid ATS Scorer (Ours)',
    spearman: null,
    kendall: null,
    ndcg5: null,
    status: 'Target >= 0.65 Spearman',
    notes: 'Combines lexical + semantic + alias-normalized skill coverage + ATS format rules.',
  },
]

export const BIAS_ROBUSTNESS_CHECKS = [
  {
    name: 'Identity & gender-word swap',
    protocol: 'Swap candidate names and gender-coded terms across paired resumes; strip photos and personal details.',
    criterion: 'Average score change <= 1 point (~0 expected since personal identifiers are excluded).',
  },
  {
    name: 'Section reorder & bullet paraphrase',
    protocol: 'Reorder standard sections and rephrase equivalent bullet points while keeping factual content identical.',
    criterion: 'Overall score remains stable across equivalent representations.',
  },
  {
    name: 'Keyword-stuffing resistance',
    protocol: 'Append repeated hidden or out-of-context JD keywords to a weak resume.',
    criterion: 'Semantic relevance and format checks prevent artificial score inflation.',
  },
]

export const ERROR_ANALYSIS_PATTERNS = [
  {
    caseTitle: 'Two-column designer PDFs',
    symptom: 'Interleaved text stream merges left sidebar skills into experience lines.',
    mitigation: 'Detect column bounding boxes in PyMuPDF, apply reading-order heuristics, and flag with High severity (-5 pts).',
  },
  {
    caseTitle: 'Unlisted domain skill aliases',
    symptom: 'Abbreviations like "k8s", "tf", or "sklearn" miss exact string matching.',
    mitigation: 'Expand ESCO + custom alias JSON dictionary and apply > 0.80 embedding near-match credit.',
  },
  {
    caseTitle: 'Scanned image-only PDFs',
    symptom: 'Extractor returns fewer than 50 characters on multi-page visual resumes.',
    mitigation: 'Trigger Critical scanned-PDF warning immediately instead of silently scoring zero.',
  },
]
