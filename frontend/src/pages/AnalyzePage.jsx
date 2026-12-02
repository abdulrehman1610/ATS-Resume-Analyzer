import {
  AlertCircle,
  CheckCircle2,
  FileText,
  Loader2,
  ShieldCheck,
  Sparkles,
  Upload,
  X,
} from 'lucide-react'
import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import PageShell from '../components/layout/PageShell'
import PillButton from '../components/ui/PillButton'
import TagPill from '../components/ui/TagPill'
import { SAMPLE_ANALYSES } from '../data/samples'
import { analyzeResume } from '../services/api'

const MAX_FILE_BYTES = 5 * 1024 * 1024
const ACCEPTED_EXTENSIONS = ['.pdf', '.docx']

function validateResumeFile(file) {
  if (!file) return 'Select a PDF or DOCX resume file.'
  const lower = file.name.toLowerCase()
  const validExt = ACCEPTED_EXTENSIONS.some((ext) => lower.endsWith(ext))
  if (!validExt) {
    return 'Unsupported file format. Please upload a PDF or DOCX file.'
  }
  if (file.size > MAX_FILE_BYTES) {
    return 'File exceeds the 5 MB limit. Compress or export a smaller PDF/DOCX.'
  }
  return ''
}

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

export default function AnalyzePage() {
  const navigate = useNavigate()
  const fileInputRef = useRef(null)

  const [file, setFile] = useState(null)
  const [dragActive, setDragActive] = useState(false)
  const [jobDescription, setJobDescription] = useState('')
  const [includeRewrites, setIncludeRewrites] = useState(true)
  const [error, setError] = useState('')
  const [isAnalyzing, setIsAnalyzing] = useState(false)

  const wordCount = jobDescription.trim() ? jobDescription.trim().split(/\s+/).length : 0

  const handleFilePick = (picked) => {
    const validationError = validateResumeFile(picked)
    if (validationError) {
      setError(validationError)
      setFile(null)
      return
    }
    setError('')
    setFile(picked)
  }

  const handleDrop = (event) => {
    event.preventDefault()
    setDragActive(false)
    const dropped = event.dataTransfer.files?.[0]
    if (dropped) handleFilePick(dropped)
  }

  const handleLoadSample = (sample) => {
    setError('')
    const syntheticFile = new File(['sample'], sample.fileName, {
      type: sample.fileName.endsWith('.docx')
        ? 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        : 'application/pdf',
    })
    setFile(syntheticFile)
    setJobDescription(sample.jobDescription)
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    const fileError = validateResumeFile(file)
    if (fileError) {
      setError(fileError)
      return
    }
    if (jobDescription.trim().length < 40) {
      setError('Paste a full job description (at least 40 characters) for accurate scoring.')
      return
    }

    setError('')
    setIsAnalyzing(true)
    try {
      const result = await analyzeResume({
        file,
        jobDescription,
        includeRewrites,
      })
      sessionStorage.setItem('ats:lastAnalysis', JSON.stringify(result))
      navigate('/results', { state: { analysis: result } })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to analyze resume right now.')
    } finally {
      setIsAnalyzing(false)
    }
  }

  return (
    <PageShell>
      {/* Header */}
      <section className="flex flex-col items-start justify-between gap-4 rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 sm:p-8 lg:flex-row lg:items-end">
        <div className="max-w-2xl">
          <TagPill tone="brand">100-point explainable rubric</TagPill>
          <h1 className="mt-3 text-3xl font-semibold tracking-[-0.025em] text-[var(--color-ink)] sm:text-4xl">
            Check your resume against a job description
          </h1>
          <p className="mt-2 text-sm leading-relaxed text-[var(--color-text-secondary)] sm:text-base">
            Upload a PDF or DOCX resume and paste the target role. Every point across skills,
            semantic relevance, experience, education, and ATS formatting is explained.
          </p>
        </div>

        <div className="inline-flex items-center gap-2 rounded-full border border-[var(--color-border)] bg-[var(--color-success-soft)] px-3.5 py-2 text-xs font-medium text-[var(--color-ink)]">
          <ShieldCheck className="h-4 w-4 shrink-0 text-[var(--color-success)]" />
          <span>Processed in memory · never stored</span>
        </div>
      </section>

      {/* Main form */}
      <form onSubmit={handleSubmit} className="flex flex-col gap-6">
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* Left: Drop zone card */}
          <div className="flex flex-col justify-between gap-5 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)]">
            <div>
              <div className="flex items-center justify-between gap-2">
                <h2 className="text-base font-semibold text-[var(--color-ink)]">
                  1. Upload resume
                </h2>
                <span className="font-mono-num text-xs text-[var(--color-text-muted)]">
                  PDF or DOCX · max 5 MB
                </span>
              </div>
              <p className="mt-1 text-xs text-[var(--color-text-secondary)]">
                Text-selectable PDF or DOCX files work best. Scanned image PDFs are automatically
                flagged.
              </p>

              <div
                onDragOver={(e) => {
                  e.preventDefault()
                  setDragActive(true)
                }}
                onDragLeave={() => setDragActive(false)}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault()
                    fileInputRef.current?.click()
                  }
                }}
                className={`mt-4 flex min-h-[180px] cursor-pointer flex-col items-center justify-center rounded-[20px] border-2 border-dashed p-5 text-center transition-colors sm:min-h-[220px] sm:p-6 ${
                  dragActive
                    ? 'border-[var(--color-brand)] bg-[var(--color-brand-soft)]'
                    : file
                      ? 'border-[var(--color-success)] bg-[var(--color-success-soft)]/50'
                      : 'border-[var(--color-border)] bg-[var(--color-bg)] hover:border-[var(--color-brand)]'
                }`}
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,.docx"
                  className="hidden"
                  onChange={(e) => {
                    const picked = e.target.files?.[0]
                    if (picked) handleFilePick(picked)
                  }}
                />

                {file ? (
                  <div className="flex flex-col items-center gap-3">
                    <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[var(--color-success-soft)] text-[var(--color-success)] ring-1 ring-[#BBF7D0]">
                      <CheckCircle2 className="h-6 w-6" />
                    </span>
                    <div>
                      <p className="text-sm font-semibold text-[var(--color-ink)]">{file.name}</p>
                      <p className="font-mono-num mt-0.5 text-xs text-[var(--color-text-muted)]">
                        {formatBytes(file.size)} · Ready to analyze
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation()
                        setFile(null)
                        if (fileInputRef.current) fileInputRef.current.value = ''
                      }}
                      className="inline-flex items-center gap-1 rounded-full border border-[var(--color-border)] bg-white px-3 py-1 text-xs font-medium text-[var(--color-text-secondary)] hover:text-[var(--color-penalty)]"
                    >
                      <X className="h-3.5 w-3.5" />
                      Remove file
                    </button>
                  </div>
                ) : (
                  <div className="flex flex-col items-center gap-3">
                    <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[var(--color-brand-soft)] text-[var(--color-brand)]">
                      <Upload className="h-5 w-5" />
                    </span>
                    <div>
                      <p className="text-sm font-semibold text-[var(--color-ink)]">
                        Drop your resume here, or click to browse
                      </p>
                      <p className="mt-1 text-xs text-[var(--color-text-secondary)]">
                        Supports PDF and DOCX up to 5 MB
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>

            <label className="flex cursor-pointer items-start gap-3 rounded-xl border border-[var(--color-border)] bg-[var(--color-bg)] p-3.5">
              <input
                type="checkbox"
                checked={includeRewrites}
                onChange={(e) => setIncludeRewrites(e.target.checked)}
                className="mt-0.5 h-4 w-4 accent-[var(--color-brand)]"
              />
              <div>
                <div className="flex items-center gap-1.5 text-xs font-semibold text-[var(--color-ink)]">
                  <Sparkles className="h-3.5 w-3.5 text-[var(--color-brand)]" />
                  <span>Include facts-only bullet rewrite suggestions</span>
                </div>
                <p className="mt-0.5 text-xs text-[var(--color-text-secondary)]">
                  Optional LLM pass rewrites weak bullets using only facts already in your resume.
                </p>
              </div>
            </label>
          </div>

          {/* Right: Job description textarea card */}
          <div className="flex flex-col gap-3 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)]">
            <div className="flex items-center justify-between gap-2">
              <label htmlFor="jd-input" className="text-base font-semibold text-[var(--color-ink)]">
                2. Job description
              </label>
              <span className="font-mono-num text-xs text-[var(--color-text-muted)]">
                {wordCount} words
              </span>
            </div>
            <p className="text-xs text-[var(--color-text-secondary)]">
              Include both required (&ldquo;must have&rdquo;) and preferred (&ldquo;nice to
              have&rdquo;) sections when available.
            </p>

            <textarea
              id="jd-input"
              rows={11}
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Paste the job title, responsibilities, required skills, and preferred qualifications here..."
              className="mt-1 w-full flex-1 resize-y rounded-2xl border border-[var(--color-border)] bg-[var(--color-bg)] p-4 text-sm leading-relaxed text-[var(--color-ink)] placeholder:text-[var(--color-text-muted)] focus:border-[var(--color-brand)] focus:bg-white focus:outline-none"
            />
          </div>
        </div>

        {/* Error alert */}
        {error && (
          <div
            role="alert"
            className="flex items-center gap-2.5 rounded-2xl border border-[#FECACA] bg-[var(--color-penalty-soft)] px-4 py-3 text-sm font-medium text-[var(--color-penalty)]"
          >
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Submit & Use a sample row */}
        <div className="flex flex-col items-start justify-between gap-4 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] px-6 py-5 sm:flex-row sm:items-center">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-semibold text-[var(--color-text-secondary)]">
              Use a sample:
            </span>
            {SAMPLE_ANALYSES.map((sample) => (
              <button
                key={sample.id}
                type="button"
                onClick={() => handleLoadSample(sample)}
                className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-[var(--color-border)] bg-[var(--color-bg)] px-3 py-1.5 text-xs font-medium text-[var(--color-ink)] transition-colors hover:border-[var(--color-brand)] hover:text-[var(--color-brand)]"
              >
                <FileText className="h-3.5 w-3.5 text-[var(--color-brand)]" />
                <span>{sample.jobTitle}</span>
              </button>
            ))}
          </div>

          <div className="flex w-full flex-col gap-2.5 sm:w-auto sm:flex-row sm:items-center sm:gap-3">
            <PillButton
              to="/results?sample=junior-ds"
              variant="secondary"
              size="md"
              className="w-full sm:w-auto"
            >
              View sample report
            </PillButton>
            <PillButton
              type="submit"
              variant="primary"
              size="md"
              disabled={isAnalyzing}
              className="w-full sm:w-auto"
            >
              {isAnalyzing ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  <span>Analyzing...</span>
                </>
              ) : (
                <span>Analyze resume</span>
              )}
            </PillButton>
          </div>
        </div>
      </form>
    </PageShell>
  )
}
