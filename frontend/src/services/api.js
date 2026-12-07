import { RANK_CANDIDATES } from '../data/rankSamples'
import { getSampleById } from '../data/samples'

const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')
const SHOULD_TRY_PROXY = Boolean(import.meta.env.DEV) && !API_BASE

function buildApiUrl(path) {
  return API_BASE ? `${API_BASE}${path}` : path
}

async function parseErrorDetail(response, fallback) {
  try {
    const body = await response.json()
    if (body && typeof body.detail === 'string' && body.detail.trim()) {
      return body.detail
    }
  } catch {
    // ignore JSON parse errors
  }
  return fallback
}

const KNOWN_SKILLS = [
  'Python',
  'SQL',
  'PostgreSQL',
  'Pandas',
  'NumPy',
  'scikit-learn',
  'FastAPI',
  'Docker',
  'Git',
  'React',
  'TypeScript',
  'JavaScript',
  'Tailwind CSS',
  'Tableau',
  'Power BI',
  'AWS',
  'MLflow',
  'PyTorch',
  'TensorFlow',
  'Redis',
  'pytest',
  'Node.js',
  'REST APIs',
  'Linux',
]

function extractSkillsFromText(text) {
  const lower = text.toLowerCase()
  return KNOWN_SKILLS.filter((skill) => {
    const escaped = skill.toLowerCase().replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    return new RegExp(`(^|[^a-z0-9])${escaped}([^a-z0-9]|$)`, 'i').test(lower)
  })
}

function normalizeBackendResponse(data, fileName, jobDescription) {
  const b = data.breakdown || {}
  const skills = b.skills || { score: 0, max: 35, matched: [], missing_required: [], missing_preferred: [] }
  const semantic = b.semantic || { score: 0, max: 25 }
  const experience = b.experience || { score: 0, max: 15 }
  const education = b.education || { score: 0, max: 5 }
  const format = b.format || { score: 0, max: 20, issues: [] }

  return {
    id: 'live-api',
    jobTitle: jobDescription.split('\n')[0]?.slice(0, 60) || 'Target Role',
    fileName,
    overallScore: data.overall_score ?? 0,
    mode: 'api',
    jobDescription,
    breakdown: {
      skills: {
        score: skills.score ?? 0,
        max: skills.max ?? 35,
        matched: skills.matched ?? [],
        partial: skills.partial ?? [],
        missingRequired: skills.missing_required ?? [],
        missingPreferred: skills.missing_preferred ?? [],
      },
      semantic: {
        score: semantic.score ?? 0,
        max: semantic.max ?? 25,
        lexicalCosine: semantic.lexical_cosine ?? 0,
        embeddingCosine: semantic.embedding_cosine ?? 0,
        note: semantic.note || 'Computed via hybrid lexical and embedding similarity.',
      },
      experience: {
        score: experience.score ?? 0,
        max: experience.max ?? 15,
        yearsFound: experience.years_found,
        yearsRequired: experience.years_required,
        titleFit: experience.title_fit || 'Evaluated from parsed work history',
      },
      education: {
        score: education.score ?? 0,
        max: education.max ?? 5,
        degreeFound: education.degree_found || 'Parsed from Education section',
        degreeRequired: education.degree_required || '',
      },
      format: {
        score: format.score ?? 0,
        max: format.max ?? 20,
        issues: (format.issues ?? []).map((issue) => ({
          rule: issue.rule,
          severity: issue.severity || 'medium',
          penalty: issue.penalty ?? 0,
          detail: issue.detail || 'Flagged by ATS layout compliance rules.',
        })),
      },
    },
    fixes: (data.suggestions ?? [])
      .map((s) => ({
        points: s.points_recoverable ?? 0,
        title: s.text || s.title,
        description: s.detail || 'Suggested by deterministic ATS analyzer.',
        category: s.type || 'Improvement',
      }))
      .sort((a, bItem) => bItem.points - a.points),
    warnings: data.warnings ?? [],
    rewrites: data.rewrites ?? [],
    resumePreview: data.resume_preview ?? null,
  }
}

export async function analyzeResume({ file, jobDescription, includeRewrites = true }) {
  // Synthetic 6-byte sample stub created by AnalyzePage "Load sample" button uses local preview
  const isSyntheticSample = file && file.size <= 16
  if ((API_BASE || SHOULD_TRY_PROXY) && !isSyntheticSample) {
    const formData = new FormData()
    formData.append('resume', file)
    formData.append('job_description', jobDescription)
    formData.append('include_rewrites', String(includeRewrites))

    try {
      const response = await fetch(buildApiUrl('/api/v1/analyze'), {
        method: 'POST',
        body: formData,
      })

      if (response.ok) {
        const payload = await response.json()
        return normalizeBackendResponse(payload, file.name, jobDescription)
      }

      // Surface validation errors (400/413/422) directly; fall back only if proxy target is down (502/503/504)
      if (API_BASE || (response.status >= 400 && response.status < 500)) {
        const detail = await parseErrorDetail(
          response,
          `Analysis request failed with status ${response.status}.`,
        )
        throw new Error(detail)
      }
    } catch (err) {
      if (API_BASE || !(err instanceof TypeError)) {
        throw err
      }
      // Local dev server running without FastAPI backend -> fall back cleanly to preview mode
    }
  }

  // Deterministic local preview when FastAPI backend is not connected yet
  await new Promise((resolve) => setTimeout(resolve, 650))

  const base = getSampleById('junior-ds')
  const jdSkills = extractSkillsFromText(jobDescription)
  const matched = jdSkills.length > 0 ? jdSkills.slice(0, Math.max(1, Math.ceil(jdSkills.length * 0.72))) : base.breakdown.skills.matched
  const missingRequired = jdSkills.length > 1 ? jdSkills.slice(matched.length, matched.length + 2) : base.breakdown.skills.missingRequired
  const missingPreferred = jdSkills.length > 3 ? jdSkills.slice(matched.length + 2, matched.length + 4) : base.breakdown.skills.missingPreferred

  const skillRatio = jdSkills.length > 0 ? matched.length / jdSkills.length : 26 / 35
  const skillsScore = Math.min(35, Math.max(12, Math.round(skillRatio * 35)))
  const semanticScore = 18
  const experienceScore = 10
  const educationScore = 5
  const formatScore = file.name.toLowerCase().endsWith('.docx') ? 16 : 13
  const overallScore = skillsScore + semanticScore + experienceScore + educationScore + formatScore

  const firstLine = jobDescription.trim().split('\n')[0] || 'Target Role'
  const jobTitle = firstLine.length > 56 ? `${firstLine.slice(0, 53)}...` : firstLine

  return {
    ...base,
    id: 'local-preview',
    mode: 'preview',
    fileName: file.name,
    jobTitle,
    jobDescription,
    overallScore,
    breakdown: {
      ...base.breakdown,
      skills: {
        ...base.breakdown.skills,
        score: skillsScore,
        matched,
        missingRequired,
        missingPreferred,
      },
      semantic: { ...base.breakdown.semantic, score: semanticScore },
      experience: { ...base.breakdown.experience, score: experienceScore },
      education: { ...base.breakdown.education, score: educationScore },
      format: {
        ...base.breakdown.format,
        score: formatScore,
        issues:
          formatScore === 16
            ? [
                {
                  rule: 'Contact info placed in DOCX header',
                  severity: 'medium',
                  penalty: 2,
                  detail: 'Move email and LinkedIn link into the main document body.',
                },
                {
                  rule: 'Inconsistent date formatting',
                  severity: 'low',
                  penalty: 2,
                  detail: 'Use a consistent "Mon YYYY" format across all roles.',
                },
              ]
            : base.breakdown.format.issues,
      },
    },
    rewrites: includeRewrites ? base.rewrites : [],
  }
}

export async function rankResumes({ files, jobDescription }) {
  if (API_BASE || SHOULD_TRY_PROXY) {
    const formData = new FormData()
    files.forEach((f) => formData.append('resumes', f))
    formData.append('job_description', jobDescription)

    try {
      const response = await fetch(buildApiUrl('/api/v1/rank'), {
        method: 'POST',
        body: formData,
      })

      if (response.ok) {
        return response.json()
      }

      if (API_BASE || (response.status >= 400 && response.status < 500)) {
        const detail = await parseErrorDetail(
          response,
          `Ranking request failed with status ${response.status}.`,
        )
        throw new Error(detail)
      }
    } catch (err) {
      if (API_BASE || !(err instanceof TypeError)) {
        throw err
      }
    }
  }

  await new Promise((resolve) => setTimeout(resolve, 650))

  if (!files || files.length === 0) {
    return { mode: 'sample', candidates: RANK_CANDIDATES }
  }

  const jdSkills = extractSkillsFromText(jobDescription)
  const requiredTotal = Math.max(4, Math.min(8, jdSkills.length || 6))

  const candidates = files
    .map((file, idx) => {
      const seed = (file.name.length * 7 + idx * 13) % 34
      const score = Math.max(44, Math.min(88, 84 - seed))
      const requiredMatched = Math.max(2, Math.min(requiredTotal, Math.round((score / 100) * requiredTotal)))
      const formatIssues = score >= 78 ? 0 : score >= 65 ? 1 : 2
      const skills = Math.round((score / 100) * 35)
      const semantic = Math.round((score / 100) * 25)
      const experience = Math.round((score / 100) * 15)
      const education = 5
      const format = Math.max(7, Math.min(20, score - skills - semantic - experience - education))
      return {
        fileName: file.name,
        score,
        requiredMatched,
        requiredTotal,
        topGap:
          requiredMatched < requiredTotal
            ? `Missing required: ${jdSkills[requiredMatched] || 'Docker'}`
            : 'No required skill gaps',
        formatIssues,
        formatSummary: formatIssues === 0 ? 'Clean single-column layout' : `${formatIssues} layout check(s) flagged`,
        breakdown: { skills, semantic, experience, education, format },
        topFix:
          formatIssues > 0
            ? '+5 pts — Flatten multi-column blocks to single-column linear order'
            : '+3 pts — Quantify project outcomes in Experience bullets',
      }
    })
    .sort((a, b) => b.score - a.score)
    .map((item, idx) => ({ ...item, rank: idx + 1 }))

  return { mode: 'preview', candidates }
}

export async function checkHealth() {
  if (!API_BASE && !SHOULD_TRY_PROXY) return { connected: false, mode: 'preview' }
  try {
    const response = await fetch(buildApiUrl('/health'))
    return { connected: response.ok, mode: response.ok ? 'api' : 'preview' }
  } catch {
    return { connected: false, mode: 'preview' }
  }
}
