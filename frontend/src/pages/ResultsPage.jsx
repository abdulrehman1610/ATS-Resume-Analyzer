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
  const totalRecoverable = (analysis.fixes ?? []).reduce((sum, f) => sum + (f.points || 0), 0)
  const sortedFixes = [...(analysis.fixes ?? [])].sort((a, b) => b.points - a.points)

  const requiredRows = [
    ...(breakdown.skills.matched ?? []).map((skill) => ({
      skill,
      status: 'matched',
      detail: 'Found in resume',
    })),
    ...(breakdown.skills.partial ?? []).map((p) => ({
      skill: p.jdTerm,
      status: 'partial',
      detail: `Near match: ${p.resumeTerm} (${Math.round(p.similarity * 100)}%)`,
    })),
    ...(breakdown.skills.missingRequired ?? []).map((skill) => ({
      skill,
      status: 'missing_required',
      detail: 'Required in JD',
    })),
  ]

  const preferredRows = (breakdown.skills.missingPreferred ?? []).map((skill) => ({
    skill,
    status: 'missing_preferred',
    detail: 'Preferred in JD',
  }))

  return (
    <PageShell>
      {/* Top Header */}
      <section className="flex flex-col justify-between gap-4 rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 sm:p-8 lg:flex-row lg:items-center">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <TagPill tone={analysis.mode === 'api' ? 'success' : 'brand'}>
              {analysis.mode === 'api'
                ? 'Live FastAPI analysis'
                : analysis.mode === 'preview'
                  ? 'Local preview mode'
                  : 'Sample analysis report'}
            </TagPill>
            <span className="font-mono-num text-xs text-[var(--color-text-muted)]">
              {analysis.fileName}
            </span>
          </div>
          <h1 className="mt-2.5 text-2xl font-semibold tracking-[-0.02em] text-[var(--color-ink)] sm:text-3xl">
            {analysis.jobTitle}
          </h1>
          <p className="mt-1 text-xs text-[var(--color-text-secondary)]">
            Every score point is tied to explicit skill, semantic, experience, education, or layout
            evidence.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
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
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-[var(--color-border)] bg-[var(--color-surface)] px-4 py-3 text-xs">
          <div className="flex items-center gap-2 text-[var(--color-text-secondary)]">
            <Info className="h-4 w-4 shrink-0 text-[var(--color-brand)]" />
            <span>
              {analysis.mode === 'preview'
                ? 'Showing local preview scoring (set VITE_API_BASE_URL to connect the FastAPI NLP backend).'
                : 'Viewing realistic sample output — switch samples to inspect different penalty profiles:'}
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

      {/* Score Card + 5-Component Breakdown */}
      <section className="grid grid-cols-1 gap-6 lg:grid-cols-[360px_1fr]">
        {/* Blue Overall Score Card (never bare — always explains components + recoverable pts) */}
        <div className="flex flex-col justify-between gap-5 rounded-[28px] bg-[var(--color-brand)] p-5 text-white shadow-[var(--shadow-overlay)] sm:gap-6 sm:p-7">
          <div>
            <span className="font-mono-num inline-flex rounded-full border border-white/30 bg-white/15 px-3 py-1 text-xs font-semibold">
              EXPLAINABLE ATS SCORE
            </span>
            <div className="mt-5 flex items-baseline gap-2">
              <CountUpNumber
                key={`${analysis.id}-${analysis.overallScore}`}
                value={analysis.overallScore}
                delay={0.12}
                duration={0.85}
                className="font-mono-num text-5xl leading-none font-bold tracking-tight sm:text-6xl"
              />
              <span className="font-mono-num text-xl font-medium text-white/80">/ 100</span>
            </div>
            <p className="font-mono-num mt-3 text-xs leading-relaxed text-[var(--color-brand-tint)]">
              Skills {breakdown.skills.score}/35 · Relevance {breakdown.semantic.score}/25 ·
              Experience {breakdown.experience.score}/15 · Education {breakdown.education.score}/5 ·
              Format {breakdown.format.score}/20
            </p>
          </div>

          <div className="rounded-[20px] border border-white/25 bg-white/10 p-4">
            <div className="flex items-center justify-between gap-2">
              <span className="text-xs font-medium text-white/90">Recoverable with fixes</span>
              <span className="font-mono-num text-base font-bold text-white">
                +{totalRecoverable} pts
              </span>
            </div>
            <p className="mt-1 text-xs text-[var(--color-brand-tint)]">
              {sortedFixes.length} concrete improvements prioritized by score impact below.
            </p>
          </div>
        </div>

        {/* 5-Component Breakdown Card */}
        <div className="flex flex-col justify-between gap-5 rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)] sm:p-7">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-lg font-semibold text-[var(--color-ink)]">Score breakdown</h2>
            <span className="font-mono-num text-xs text-[var(--color-text-muted)]">
              5 weighted components · 100 pts total
            </span>
          </div>

          <div className="flex flex-col gap-4">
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
              tone={breakdown.education.score === breakdown.education.max ? 'success' : 'brand'}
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

      {/* Main Detail Grid: Resume + Format Issues (Left) & Fixes + Skills + Rewrites (Right) */}
      <section className="grid grid-cols-1 items-start gap-6 lg:grid-cols-[1.05fr_1fr]">
        {/* Left column */}
        <div className="flex flex-col gap-6">
          {analysis.resumePreview && (
            <PaperResumeSheet
              resume={analysis.resumePreview}
              score={analysis.overallScore}
              formatPenalty={analysis.resumePreview.formatPenalty}
            />
          )}

          {/* ATS Format Issues & Warnings */}
          <div className="flex flex-col gap-4 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)]">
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
              <div className="flex flex-col gap-2.5">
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
        </div>

        {/* Right column */}
        <div className="flex flex-col gap-6">
          {/* What to fix (sorted by points recoverable) */}
          <div className="flex flex-col gap-4 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)]">
            <div className="flex items-center justify-between gap-2">
              <h2 className="text-base font-semibold text-[var(--color-ink)]">What to fix</h2>
              <span className="font-mono-num text-xs font-semibold text-[var(--color-success)]">
                Sorted by points recoverable
              </span>
            </div>

            <div className="flex flex-col gap-2.5">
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

          {/* Skill match card (Required vs Preferred) */}
          <div className="flex flex-col gap-4 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)]">
            <div className="flex items-center justify-between gap-2">
              <h2 className="text-base font-semibold text-[var(--color-ink)]">Skill match</h2>
              <span className="font-mono-num text-xs text-[var(--color-text-muted)]">
                Required vs preferred
              </span>
            </div>

            <div>
              <h3 className="font-mono-num text-[11px] font-bold uppercase tracking-wider text-[var(--color-text-muted)]">
                Required & matched skills
              </h3>
              <div className="mt-1">
                {requiredRows.map((row, idx) => (
                  <SkillRow
                    key={`${row.skill}-${idx}`}
                    skill={row.skill}
                    status={row.status}
                    detail={row.detail}
                  />
                ))}
              </div>
            </div>

            {preferredRows.length > 0 && (
              <div className="border-t border-[var(--color-border)] pt-3">
                <h3 className="font-mono-num text-[11px] font-bold uppercase tracking-wider text-[var(--color-text-muted)]">
                  Preferred gaps (lower weight)
                </h3>
                <div className="mt-1">
                  {preferredRows.map((row, idx) => (
                    <SkillRow
                      key={`${row.skill}-${idx}`}
                      skill={row.skill}
                      status={row.status}
                      detail={row.detail}
                    />
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Suggested Rewrite Card (Before / After + Review before using guardrail) */}
          {analysis.rewrites?.length > 0 && (
            <div className="flex flex-col gap-4 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)]">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Sparkles className="h-4 w-4 text-[var(--color-brand)]" />
                  <h2 className="text-base font-semibold text-[var(--color-ink)]">
                    Suggested rewrite
                  </h2>
                </div>
                <TagPill tone="neutral">Review before using</TagPill>
              </div>

              <div className="flex flex-col gap-4">
                {analysis.rewrites.map((item, idx) => (
                  <div
                    key={idx}
                    className="flex flex-col gap-3 rounded-2xl border border-[var(--color-border)] bg-[var(--color-bg)] p-4"
                  >
                    <div className="font-mono-num text-[11px] font-semibold text-[var(--color-text-muted)]">
                      {item.section}
                    </div>

                    <div className="rounded-xl border border-[#FECACA] bg-[var(--color-surface)] p-3">
                      <div className="font-mono-num text-[10px] font-bold uppercase tracking-wider text-[var(--color-penalty)]">
                        Before
                      </div>
                      <p className="mt-1 text-xs leading-relaxed text-[var(--color-text-secondary)]">
                        {item.before}
                      </p>
                    </div>

                    <div className="flex justify-center" aria-hidden="true">
                      <ArrowRight className="h-4 w-4 rotate-90 text-[var(--color-text-muted)]" />
                    </div>

                    <div className="rounded-xl border border-[#BBF7D0] bg-[var(--color-surface)] p-3">
                      <div className="font-mono-num text-[10px] font-bold uppercase tracking-wider text-[var(--color-success)]">
                        After (facts-only)
                      </div>
                      <p className="mt-1 text-xs leading-relaxed font-medium text-[var(--color-ink)]">
                        {item.after}
                      </p>
                    </div>

                    <p className="text-[11px] text-[var(--color-text-muted)]">{item.note}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </section>
    </PageShell>
  )
}
