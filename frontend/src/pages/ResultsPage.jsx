import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  FileWarning,
  Info,
  ListOrdered,
  Sparkles,
} from 'lucide-react'
import { useMemo } from 'react'
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import FixRow from '../components/ats/FixRow'
import FormatIssueRow from '../components/ats/FormatIssueRow'
import PaperResumeSheet from '../components/ats/PaperResumeSheet'
import ScoreBreakdownRow from '../components/ats/ScoreBreakdownRow'
import SkillRow from '../components/ats/SkillRow'
import PageShell from '../components/layout/PageShell'
import { CountUpNumber } from '../components/motion/MotionPrimitives'
import PillButton from '../components/ui/PillButton'
import TagPill from '../components/ui/TagPill'
import { getSampleById, SAMPLE_ANALYSES } from '../data/samples'

function resolveAnalysis(locationState, sampleParam) {
  if (locationState?.analysis) return locationState.analysis
  if (sampleParam) return getSampleById(sampleParam)
  try {
    const cached = sessionStorage.getItem('ats:lastAnalysis')
    if (cached) return JSON.parse(cached)
  } catch {
    // ignore storage errors
  }
  return getSampleById('junior-ds')
}

function verdictFor(score) {
  if (score >= 85) return { label: 'Strong match', className: 'text-white' }
  if (score >= 70) return { label: 'Competitive · gaps remain', className: 'text-white' }
  if (score >= 50) return { label: 'Needs targeted fixes', className: 'text-white' }
  return { label: 'Weak match', className: 'text-white' }
}

const SKILL_GROUPS = [
  { key: 'matched', title: 'Matched', dot: 'bg-[var(--color-success)]' },
  { key: 'partial', title: 'Semantic match', dot: 'bg-[var(--color-brand)]' },
  { key: 'missing_required', title: 'Required gaps', dot: 'bg-[var(--color-penalty)]' },
  { key: 'missing_preferred', title: 'Preferred gaps', dot: 'bg-[var(--color-text-muted)]' },
]

export default function ResultsPage() {
  const location = useLocation()
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const sampleParam = searchParams.get('sample')

  const analysis = useMemo(
    () => resolveAnalysis(location.state, sampleParam),
    [location.state, sampleParam],
  )

  const { breakdown } = analysis
  const overallScore = Math.max(0, Math.min(100, Math.round(analysis.overallScore ?? 0)))
  const verdict = verdictFor(overallScore)
  const totalRecoverable = (analysis.fixes ?? []).reduce((sum, f) => sum + (f.points || 0), 0)
  const sortedFixes = [...(analysis.fixes ?? [])].sort((a, b) => b.points - a.points)

  const requiredRows = [
    ...(breakdown.skills.matched ?? []).map((skill) => ({
      skill,
      status: 'matched',
    })),
    ...(breakdown.skills.partial ?? []).map((p) => ({
      skill: p.jdTerm,
      status: 'partial',
      detail: `${Math.round(p.similarity * 100)}% via ${p.resumeTerm}`,
    })),
    ...(breakdown.skills.missingRequired ?? []).map((skill) => ({
      skill,
      status: 'missing_required',
    })),
  ]

  const preferredRows = (breakdown.skills.missingPreferred ?? []).map((skill) => ({
    skill,
    status: 'missing_preferred',
  }))

  const skillGroups = SKILL_GROUPS.map((group) => ({
    ...group,
    rows: [...requiredRows, ...preferredRows].filter((row) => row.status === group.key),
  })).filter((group) => group.rows.length > 0)

  const requiredTotal = requiredRows.length
  const requiredMatched = requiredRows.filter((row) => row.status !== 'missing_required').length

  return (
    <PageShell>
      {/* Header */}
      <section className="flex flex-col gap-4 rounded-[24px] border border-[var(--color-border)] bg-[var(--color-surface)] p-5 sm:p-6 lg:flex-row lg:items-center lg:justify-between">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <TagPill tone={analysis.mode === 'api' ? 'success' : 'brand'}>
              {analysis.mode === 'api'
                ? 'Live FastAPI analysis'
                : analysis.mode === 'preview'
                  ? 'Local preview mode'
                  : 'Sample analysis report'}
            </TagPill>
            <span className="font-mono-num truncate text-xs text-[var(--color-text-muted)]">
              {analysis.fileName}
            </span>
          </div>
          <h1 className="mt-2 text-2xl font-semibold tracking-[-0.02em] text-[var(--color-ink)] sm:text-[28px]">
            {analysis.jobTitle}
          </h1>
          <p className="mt-1 text-xs text-[var(--color-text-secondary)]">
            Every score point is tied to explicit skill, semantic, experience, education, or layout
            evidence.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <PillButton to="/analyze" variant="secondary" size="sm">
            <ArrowLeft className="h-3.5 w-3.5" />
            <span>Analyze another</span>
          </PillButton>
          <PillButton to="/rank" variant="primary" size="sm">
            <ListOrdered className="h-3.5 w-3.5" />
            <span>Rank multiple resumes</span>
          </PillButton>
        </div>
      </section>

      {/* Sample switcher when inspecting samples */}
      {analysis.mode !== 'api' && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-[var(--color-border)] bg-[var(--color-surface)] px-4 py-2.5 text-xs">
          <div className="flex min-w-0 items-center gap-2 text-[var(--color-text-secondary)]">
            <Info className="h-4 w-4 shrink-0 text-[var(--color-brand)]" />
            <span>
              {analysis.mode === 'preview'
                ? 'Local preview scoring — set VITE_API_BASE_URL to connect the FastAPI backend.'
                : 'Sample output — switch to inspect different penalty profiles:'}
            </span>
          </div>
          <div className="flex flex-wrap items-center gap-1.5">
            {SAMPLE_ANALYSES.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => navigate(`/results?sample=${item.id}`, { replace: true })}
                className={`cursor-pointer rounded-full border px-3 py-1 text-xs font-medium transition-colors ${
                  analysis.id === item.id
                    ? 'border-[var(--color-brand)] bg-[var(--color-brand-soft)] text-[var(--color-brand)]'
                    : 'border-[var(--color-border)] bg-[var(--color-bg)] text-[var(--color-text-secondary)] hover:text-[var(--color-ink)]'
                }`}
              >
                {item.jobTitle} ({item.overallScore})
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Score + breakdown */}
      <section className="grid gap-4 lg:grid-cols-[300px_1fr]">
        <div className="flex flex-col justify-between gap-4 rounded-[24px] bg-[var(--color-brand)] p-5 text-white shadow-[var(--shadow-overlay)]">
          <div>
            <span className="font-mono-num inline-flex rounded-full border border-white/30 bg-white/15 px-2.5 py-1 text-[10px] font-semibold tracking-[0.08em]">
              EXPLAINABLE ATS SCORE
            </span>
            <div className="mt-3 flex items-baseline gap-1.5">
              <CountUpNumber
                key={`${analysis.id}-${overallScore}`}
                value={overallScore}
                delay={0.12}
                duration={0.85}
                className="font-mono-num text-5xl leading-none font-bold tracking-tight"
              />
              <span className="font-mono-num text-lg font-medium text-white/80">/ 100</span>
            </div>
            <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-white/20">
              <div className="h-full rounded-full bg-white" style={{ width: `${overallScore}%` }} />
            </div>
            <div className="mt-3 flex flex-wrap items-center gap-x-2 gap-y-1">
              <span className="rounded-full bg-white/15 px-2 py-0.5 text-[11px] font-semibold">
                {verdict.label}
              </span>
              <span className="font-mono-num text-[11px] text-[var(--color-brand-tint)]">
                {requiredMatched}/{requiredTotal} required · {breakdown.format.issues.length}{' '}
                layout rule(s)
              </span>
            </div>
          </div>

          <div className="rounded-2xl border border-white/25 bg-white/10 p-3.5">
            <div className="flex items-center justify-between gap-2">
              <span className="text-xs font-medium text-white/90">Recoverable with fixes</span>
              <span className="font-mono-num text-base font-bold text-white">
                +{totalRecoverable} pts
              </span>
            </div>
            <p className="mt-0.5 text-[11px] text-[var(--color-brand-tint)]">
              {sortedFixes.length} ranked improvements, highest impact first.
            </p>
          </div>
        </div>

        <div className="flex flex-col justify-between gap-4 rounded-[24px] border border-[var(--color-border)] bg-[var(--color-surface)] p-5 shadow-[var(--shadow-card)] sm:p-6">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <h2 className="text-base font-semibold text-[var(--color-ink)]">Score breakdown</h2>
            <span className="font-mono-num text-[11px] text-[var(--color-text-muted)]">
              5 weighted components · 100 pts total
            </span>
          </div>

          <div className="flex flex-col gap-3">
            <ScoreBreakdownRow
              label="Skills coverage"
              score={breakdown.skills.score}
              max={breakdown.skills.max}
              note={`${breakdown.skills.matched.length} matched · ${breakdown.skills.missingRequired.length} missing required`}
              tone="brand"
            />
            <ScoreBreakdownRow
              label="Semantic relevance"
              score={breakdown.semantic.score}
              max={breakdown.semantic.max}
              note={breakdown.semantic.note}
              tone="brand"
            />
            <ScoreBreakdownRow
              label="Experience & title fit"
              score={breakdown.experience.score}
              max={breakdown.experience.max}
              note={
                breakdown.experience.yearsFound != null
                  ? `${breakdown.experience.yearsFound} yrs found vs ${breakdown.experience.yearsRequired} yrs target`
                  : breakdown.experience.titleFit
              }
              tone="brand"
            />
            <ScoreBreakdownRow
              label="Education fit"
              score={breakdown.education.score}
              max={breakdown.education.max}
              note={breakdown.education.degreeFound}
              tone={breakdown.education.score >= breakdown.education.max ? 'success' : 'brand'}
            />
            <ScoreBreakdownRow
              label="ATS format compliance"
              score={breakdown.format.score}
              max={breakdown.format.max}
              note={`${breakdown.format.issues.length} layout rule deduction(s)`}
              tone={breakdown.format.score < 15 ? 'penalty' : 'brand'}
            />
          </div>
        </div>
      </section>

      {/* Detail: resume evidence on the left, actions on the right */}
      <section className="grid items-start gap-4 lg:grid-cols-[1.1fr_0.9fr]">
        <div className="flex flex-col gap-4">
          {analysis.resumePreview && (
            <PaperResumeSheet
              resume={analysis.resumePreview}
              score={overallScore}
              formatPenalty={analysis.resumePreview.formatPenalty}
            />
          )}

          <div className="flex flex-col gap-3 rounded-[24px] border border-[var(--color-border)] bg-[var(--color-surface)] p-5 shadow-[var(--shadow-card)] sm:p-6">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <FileWarning className="h-4 w-4 text-[var(--color-penalty)]" />
                <h2 className="text-base font-semibold text-[var(--color-ink)]">
                  ATS format issues
                </h2>
              </div>
              <span className="font-mono-num text-xs font-bold text-[var(--color-penalty)]">
                {breakdown.format.score} / {breakdown.format.max}
              </span>
            </div>

            {breakdown.format.issues.length > 0 ? (
              <div className="flex flex-col gap-2">
                {breakdown.format.issues.map((issue, idx) => (
                  <FormatIssueRow
                    key={`${issue.rule}-${idx}`}
                    rule={issue.rule}
                    severity={issue.severity}
                    penalty={issue.penalty}
                    detail={issue.detail}
                  />
                ))}
              </div>
            ) : (
              <p className="text-sm text-[var(--color-success)]">
                No ATS layout penalties detected.
              </p>
            )}

            {analysis.warnings?.length > 0 && (
              <div className="mt-1 flex flex-col gap-2 border-t border-[var(--color-border)] pt-3">
                {analysis.warnings.map((warn, idx) => (
                  <div
                    key={idx}
                    className="flex items-center gap-2 text-xs text-[var(--color-text-secondary)]"
                  >
                    <AlertTriangle className="h-3.5 w-3.5 shrink-0 text-[#B45309]" />
                    <span>{warn}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="flex flex-col gap-3 rounded-[24px] border border-[var(--color-border)] bg-[var(--color-surface)] p-5 shadow-[var(--shadow-card)] sm:p-6">
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <h2 className="text-base font-semibold text-[var(--color-ink)]">Skill match</h2>
              <span className="font-mono-num text-[11px] text-[var(--color-text-muted)]">
                {requiredMatched}/{requiredTotal} required covered
                {preferredRows.length > 0 ? ` · ${preferredRows.length} preferred gap(s)` : ''}
              </span>
            </div>

            <div className="flex flex-col gap-2.5">
              {skillGroups.map((group) => (
                <div key={group.key} className="flex flex-col gap-1.5">
                  <h3 className="flex items-center gap-1.5 font-mono-num text-[10px] font-bold uppercase tracking-[0.08em] text-[var(--color-text-muted)]">
                    <span className={`h-1.5 w-1.5 rounded-full ${group.dot}`} aria-hidden="true" />
                    {group.title}
                    <span className="text-[var(--color-text-muted)]">({group.rows.length})</span>
                  </h3>
                  <ul className="flex flex-wrap gap-1.5">
                    {group.rows.map((row, idx) => (
                      <SkillRow
                        key={`${group.key}-${row.skill}-${idx}`}
                        skill={row.skill}
                        status={row.status}
                        detail={row.detail}
                      />
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="flex flex-col gap-4">
          <div className="flex flex-col gap-3 rounded-[24px] border border-[var(--color-border)] bg-[var(--color-surface)] p-5 shadow-[var(--shadow-card)] sm:p-6">
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <h2 className="text-base font-semibold text-[var(--color-ink)]">What to fix</h2>
              <span className="font-mono-num text-[11px] font-semibold text-[var(--color-success)]">
                Sorted by points recoverable
              </span>
            </div>

            <div className="flex flex-col gap-2">
              {sortedFixes.map((fix, idx) => (
                <FixRow
                  key={`${fix.title}-${idx}`}
                  points={fix.points}
                  title={fix.title}
                  description={fix.description}
                  category={fix.category}
                />
              ))}
            </div>
          </div>

          {analysis.rewrites?.length > 0 && (
            <div className="flex flex-col gap-3 rounded-[24px] border border-[var(--color-border)] bg-[var(--color-surface)] p-5 shadow-[var(--shadow-card)] sm:p-6">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Sparkles className="h-4 w-4 text-[var(--color-brand)]" />
                  <h2 className="text-base font-semibold text-[var(--color-ink)]">
                    Suggested rewrite
                  </h2>
                </div>
                <TagPill tone="neutral">Review before using</TagPill>
              </div>

              <div className="flex flex-col gap-2.5">
                {analysis.rewrites.map((item, idx) => (
                  <article
                    key={idx}
                    className="flex flex-col gap-2 rounded-2xl border border-[var(--color-border)] bg-[var(--color-bg)] p-3.5"
                  >
                    <div className="font-mono-num text-[10px] font-semibold uppercase tracking-[0.08em] text-[var(--color-text-muted)]">
                      {item.section}
                    </div>

                    <div className="rounded-xl border border-[#FECACA] bg-[var(--color-surface)] p-2.5">
                      <div className="font-mono-num text-[10px] font-bold uppercase tracking-[0.08em] text-[var(--color-penalty)]">
                        Before
                      </div>
                      <p className="mt-0.5 text-xs leading-relaxed text-[var(--color-text-secondary)]">
                        {item.before}
                      </p>
                    </div>

                    <div className="flex justify-center" aria-hidden="true">
                      <ArrowRight className="h-3.5 w-3.5 rotate-90 text-[var(--color-text-muted)]" />
                    </div>

                    <div className="rounded-xl border border-[#BBF7D0] bg-[var(--color-surface)] p-2.5">
                      <div className="font-mono-num text-[10px] font-bold uppercase tracking-[0.08em] text-[var(--color-success)]">
                        After (facts-only)
                      </div>
                      <p className="mt-0.5 text-xs leading-relaxed font-medium text-[var(--color-ink)]">
                        {item.after}
                      </p>
                    </div>

                    <p className="text-[11px] text-[var(--color-text-muted)]">{item.note}</p>
                  </article>
                ))}
              </div>
            </div>
          )}
        </div>
      </section>
    </PageShell>
  )
}
