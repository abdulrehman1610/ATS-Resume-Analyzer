import { Cpu, Layers, ShieldAlert } from 'lucide-react'
import FormatIssueRow from '../components/ats/FormatIssueRow'
import PageShell from '../components/layout/PageShell'
import PillButton from '../components/ui/PillButton'
import TagPill from '../components/ui/TagPill'
import { ATS_FORMAT_RULES, PIPELINE_STAGES, RUBRIC_COMPONENTS } from '../data/evaluationData'

export default function HowItWorksPage() {
  return (
    <PageShell>
      {/* Header */}
      <section className="flex flex-col justify-between gap-4 rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 sm:p-8 lg:flex-row lg:items-end">
        <div className="max-w-2xl">
          <TagPill tone="brand">Transparent NLP pipeline</TagPill>
          <h1 className="mt-3 text-3xl font-semibold tracking-[-0.025em] text-[var(--color-ink)] sm:text-4xl">
            How scoring works
          </h1>
          <p className="mt-2 text-sm leading-relaxed text-[var(--color-text-secondary)] sm:text-base">
            ATS Resume Analyzer is an explainable NLP and rule-based pipeline—not a black-box LLM
            prompt wrapper. Every point out of 100 maps directly to verifiable parser, taxonomy, and
            similarity signals.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <PillButton to="/evaluation" variant="secondary" size="sm">
            View evaluation plan
          </PillButton>
          <PillButton to="/analyze" variant="primary" size="sm">
            Analyze a resume
          </PillButton>
        </div>
      </section>

      {/* 100-point rubric */}
      <section className="rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)] sm:p-8">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <Layers className="h-5 w-5 text-[var(--color-brand)]" />
            <h2 className="text-xl font-semibold text-[var(--color-ink)]">
              100-point weighted rubric
            </h2>
          </div>
          <span className="font-mono-num text-xs font-semibold text-[var(--color-text-muted)]">
            Config-driven via weights.yaml
          </span>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
          {RUBRIC_COMPONENTS.map((comp) => (
            <div
              key={comp.name}
              className="flex flex-col justify-between gap-3 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-bg)] p-5"
            >
              <div>
                <div className="flex items-baseline justify-between gap-2">
                  <h3 className="text-sm font-semibold text-[var(--color-ink)]">{comp.name}</h3>
                  <span className="font-mono-num shrink-0 rounded-full bg-[var(--color-brand)] px-2.5 py-0.5 text-xs font-bold text-white">
                    {comp.weight} pts
                  </span>
                </div>
                <p className="font-mono-num mt-2 text-[11px] text-[var(--color-brand)]">
                  {comp.method}
                </p>
              </div>
              <p className="text-xs leading-relaxed text-[var(--color-text-secondary)]">
                {comp.example}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* 7-stage pipeline */}
      <section className="rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)] sm:p-8">
        <div className="flex items-center gap-2.5">
          <Cpu className="h-5 w-5 text-[var(--color-brand)]" />
          <h2 className="text-xl font-semibold text-[var(--color-ink)]">
            Seven-stage analysis pipeline
          </h2>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2">
          {PIPELINE_STAGES.map((stage) => (
            <div
              key={stage.step}
              className="flex items-start gap-4 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-bg)] p-5"
            >
              <span className="font-mono-num flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[var(--color-ink)] text-xs font-bold text-white">
                {stage.step}
              </span>
              <div className="min-w-0">
                <h3 className="text-sm font-semibold text-[var(--color-ink)]">{stage.title}</h3>
                <p className="font-mono-num mt-0.5 text-[11px] text-[var(--color-brand)]">
                  {stage.tech}
                </p>
                <p className="mt-1.5 text-xs leading-relaxed text-[var(--color-text-secondary)]">
                  {stage.detail}
                </p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* 9 ATS format rules */}
      <section className="rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)] sm:p-8">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <ShieldAlert className="h-5 w-5 text-[var(--color-penalty)]" />
            <h2 className="text-xl font-semibold text-[var(--color-ink)]">
              ATS format compatibility rules (20 pts)
            </h2>
          </div>
          <span className="font-mono-num text-xs text-[var(--color-text-muted)]">
            9 deterministic checks · ats_rules.yaml
          </span>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-3 md:grid-cols-2">
          {ATS_FORMAT_RULES.map((item) => (
            <FormatIssueRow
              key={item.rule}
              rule={item.rule}
              severity={item.severity}
              penalty={item.penalty}
            />
          ))}
        </div>
      </section>
    </PageShell>
  )
}
