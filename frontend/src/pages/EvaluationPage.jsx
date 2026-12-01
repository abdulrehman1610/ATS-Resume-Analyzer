import { BarChart3, CheckCircle2, Scale, Wrench } from 'lucide-react'
import PageShell from '../components/layout/PageShell'
import PillButton from '../components/ui/PillButton'
import TagPill from '../components/ui/TagPill'
import {
  BASELINE_EXPERIMENTS,
  BIAS_ROBUSTNESS_CHECKS,
  ERROR_ANALYSIS_PATTERNS,
  EVALUATION_TARGETS,
} from '../data/evaluationData'

export default function EvaluationPage() {
  return (
    <PageShell>
      {/* Header */}
      <section className="flex flex-col justify-between gap-4 rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 sm:p-8 lg:flex-row lg:items-end">
        <div className="max-w-2xl">
          <TagPill tone="brand">AI Lab Evaluation Protocol</TagPill>
          <h1 className="mt-3 text-3xl font-semibold tracking-[-0.025em] text-[var(--color-ink)] sm:text-4xl">
            Evaluation, baselines & fairness
          </h1>
          <p className="mt-2 text-sm leading-relaxed text-[var(--color-text-secondary)] sm:text-base">
            Every design choice is verified against a labeled 100-pair human-rated benchmark, 50
            skill-annotated resumes, and 30 messy-layout PDFs. Metrics below reflect the PRD targets
            and populate once <code className="font-mono-num text-xs">evaluation/run_eval.py</code>{' '}
            runs.
          </p>
        </div>

        <PillButton to="/analyze" variant="primary" size="sm">
          Try the analyzer
        </PillButton>
      </section>

      {/* Target Success Metrics */}
      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {EVALUATION_TARGETS.map((item) => (
          <div
            key={item.metric}
            className="flex flex-col justify-between gap-3 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-5 shadow-[var(--shadow-card)]"
          >
            <span className="font-mono-num text-xl font-bold text-[var(--color-brand)]">
              {item.target}
            </span>
            <div>
              <h2 className="text-sm font-semibold text-[var(--color-ink)]">{item.metric}</h2>
              <p className="mt-1 text-xs text-[var(--color-text-secondary)]">{item.scope}</p>
            </div>
          </div>
        ))}
      </section>

      {/* 4-Baseline Comparison Table */}
      <section className="overflow-hidden rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] shadow-[var(--shadow-card)]">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--color-border)] px-6 py-5">
          <div className="flex items-center gap-2.5">
            <BarChart3 className="h-5 w-5 text-[var(--color-brand)]" />
            <h2 className="text-lg font-semibold text-[var(--color-ink)]">
              Baseline comparison (100 human-rated resume–JD pairs)
            </h2>
          </div>
          <TagPill tone="neutral" mono>
            Awaiting evaluation/results/
          </TagPill>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full min-w-[680px] border-collapse text-left">
            <thead>
              <tr className="border-b border-[var(--color-border)] bg-[var(--color-bg)] font-mono-num text-[11px] font-semibold uppercase tracking-wider text-[var(--color-text-muted)]">
                <th className="px-6 py-3">Model / Experiment</th>
                <th className="px-4 py-3">Spearman ρ</th>
                <th className="px-4 py-3">Kendall τ</th>
                <th className="px-4 py-3">NDCG@5</th>
                <th className="px-6 py-3">Status & rationale</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[var(--color-border)] text-sm">
              {BASELINE_EXPERIMENTS.map((row) => (
                <tr
                  key={row.id}
                  className={row.id === 'ours-hybrid' ? 'bg-[var(--color-brand-soft)]/50' : ''}
                >
                  <td className="px-6 py-4 font-semibold text-[var(--color-ink)]">{row.model}</td>
                  <td className="font-mono-num px-4 py-4 text-xs text-[var(--color-text-secondary)]">
                    {row.spearman ?? '—'}
                  </td>
                  <td className="font-mono-num px-4 py-4 text-xs text-[var(--color-text-secondary)]">
                    {row.kendall ?? '—'}
                  </td>
                  <td className="font-mono-num px-4 py-4 text-xs text-[var(--color-text-secondary)]">
                    {row.ndcg5 ?? '—'}
                  </td>
                  <td className="px-6 py-4">
                    <div className="font-mono-num text-xs font-semibold text-[var(--color-brand)]">
                      {row.status}
                    </div>
                    <p className="mt-0.5 text-xs text-[var(--color-text-secondary)]">{row.notes}</p>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Bias & Robustness + Error Analysis */}
      <section className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="flex flex-col gap-4 rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)] sm:p-7">
          <div className="flex items-center gap-2.5">
            <Scale className="h-5 w-5 text-[var(--color-success)]" />
            <h2 className="text-lg font-semibold text-[var(--color-ink)]">
              Bias & robustness checks
            </h2>
          </div>

          <div className="flex flex-col gap-3">
            {BIAS_ROBUSTNESS_CHECKS.map((check) => (
              <div
                key={check.name}
                className="rounded-2xl border border-[var(--color-border)] bg-[var(--color-bg)] p-4"
              >
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 shrink-0 text-[var(--color-success)]" />
                  <h3 className="text-sm font-semibold text-[var(--color-ink)]">{check.name}</h3>
                </div>
                <p className="mt-1.5 text-xs leading-relaxed text-[var(--color-text-secondary)]">
                  {check.protocol}
                </p>
                <p className="font-mono-num mt-2 text-[11px] font-semibold text-[var(--color-ink)]">
                  Pass criterion: {check.criterion}
                </p>
              </div>
            ))}
          </div>
        </div>

        <div className="flex flex-col gap-4 rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)] sm:p-7">
          <div className="flex items-center gap-2.5">
            <Wrench className="h-5 w-5 text-[var(--color-penalty)]" />
            <h2 className="text-lg font-semibold text-[var(--color-ink)]">
              Tracked failure modes & mitigations
            </h2>
          </div>

          <div className="flex flex-col gap-3">
            {ERROR_ANALYSIS_PATTERNS.map((item) => (
              <div
                key={item.caseTitle}
                className="rounded-2xl border border-[var(--color-border)] bg-[var(--color-bg)] p-4"
              >
                <h3 className="text-sm font-semibold text-[var(--color-ink)]">{item.caseTitle}</h3>
                <p className="mt-1 text-xs text-[var(--color-penalty)]">
                  Failure mode: {item.symptom}
                </p>
                <p className="mt-1 text-xs leading-relaxed text-[var(--color-text-secondary)]">
                  Mitigation: {item.mitigation}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>
    </PageShell>
  )
}
