import { Check, FileText, ListOrdered, ScanSearch, Upload } from 'lucide-react'
import { Link } from 'react-router-dom'
import FixRow from '../ats/FixRow'
import ScoreBreakdownRow from '../ats/ScoreBreakdownRow'
import OverlayCard from '../ui/OverlayCard'
import PillButton from '../ui/PillButton'

export default function WorkflowModesSection() {
  return (
    <section
      aria-label="Workflow and analysis modes"
      className="grid grid-cols-1 items-center gap-10 px-2 sm:px-6 lg:grid-cols-[1fr_1.1fr] lg:gap-12 lg:px-12"
    >
      {/* Left column: overlapping 3-icon trio, heading, copy, CTA, 2 mode cards */}
      <div className="flex flex-col items-start gap-6">
        <div className="flex items-center -space-x-2.5" aria-hidden="true">
          <span className="flex h-11 w-11 items-center justify-center rounded-full border-2 border-[var(--color-bg)] bg-[var(--color-brand)] text-white">
            <Upload className="h-4 w-4" strokeWidth={2.2} />
          </span>
          <span className="flex h-11 w-11 items-center justify-center rounded-full border-2 border-[var(--color-bg)] bg-[var(--color-ink)] text-white">
            <ScanSearch className="h-4 w-4" strokeWidth={2.2} />
          </span>
          <span className="flex h-11 w-11 items-center justify-center rounded-full border-2 border-[var(--color-bg)] bg-[var(--color-success)] text-white">
            <Check className="h-4 w-4" strokeWidth={2.4} />
          </span>
        </div>

        <h2 className="text-3xl leading-[1.1] font-bold tracking-[-0.025em] text-[var(--color-ink)] sm:text-[44px]">
          Upload. Analyze. Fix.
        </h2>

        <p className="max-w-[500px] text-base leading-relaxed text-[var(--color-text-secondary)]">
          Upload a PDF or DOCX resume and paste any target job description. Inspect every matched
          skill, recoverable formatting deduction, and tailored bullet rewrite—or rank an entire
          candidate batch.
        </p>

        <PillButton to="/analyze" variant="primary" size="md">
          Analyze my resume
        </PillButton>

        <div className="grid w-full grid-cols-1 gap-4 pt-2 sm:grid-cols-2">
          <Link
            to="/analyze"
            className="group flex flex-col items-start gap-3 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-5 transition-colors hover:border-[var(--color-brand)]"
          >
            <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-[var(--color-brand-soft)] text-[var(--color-brand)]">
              <FileText className="h-5 w-5" />
            </span>
            <div>
              <h3 className="text-base font-semibold text-[var(--color-ink)] group-hover:text-[var(--color-brand)]">
                Single resume
              </h3>
              <p className="mt-1 text-xs leading-relaxed text-[var(--color-text-secondary)]">
                100-point rubric, red-pen format audit, and bullet rewrites.
              </p>
            </div>
          </Link>

          <Link
            to="/rank"
            className="group flex flex-col items-start gap-3 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-5 transition-colors hover:border-[var(--color-brand)]"
          >
            <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-[var(--color-brand-soft)] text-[var(--color-brand)]">
              <ListOrdered className="h-5 w-5" />
            </span>
            <div>
              <h3 className="text-base font-semibold text-[var(--color-ink)] group-hover:text-[var(--color-brand)]">
                Rank resumes
              </h3>
              <p className="mt-1 text-xs leading-relaxed text-[var(--color-text-secondary)]">
                Compare multiple resumes side-by-side against one role.
              </p>
            </div>
          </Link>
        </div>
      </div>

      {/* Right column: large soft-blue results visual + dark overlay card */}
      <div className="relative flex flex-col justify-between gap-6 rounded-[28px] border border-[var(--color-border)] bg-[var(--color-brand-soft)] p-5 sm:p-7">
        <div className="rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-5 shadow-[var(--shadow-card)] sm:p-6">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--color-border)] pb-4">
            <span className="text-sm font-semibold text-[var(--color-ink)]">
              Junior Data Scientist · Amina_Tariq_Resume.pdf
            </span>
            <span className="font-mono-num text-sm font-bold text-[var(--color-brand)]">
              72 / 100 · 4 fixes (+16)
            </span>
          </div>

          <div className="mt-5 flex flex-col gap-4">
            <ScoreBreakdownRow label="Skills match" score={26} max={35} tone="brand" />
            <ScoreBreakdownRow label="Semantic relevance" score={18} max={25} tone="brand" />
            <ScoreBreakdownRow label="ATS format compliance" score={13} max={20} tone="penalty" />
          </div>

          <div className="mt-5">
            <FixRow
              points={5}
              title="Convert two-column skills table to a single list"
              description="Restores parser reading order across all 14 skills."
            />
          </div>
        </div>

        <OverlayCard
          tone="dark"
          title="Your score, point by point"
          subtitle="Skills 26/35 · Relevance 18/25 · Experience 10/15 · Education 5/5 · Format 13/20"
          to="/results?sample=junior-ds"
        />
      </div>
    </section>
  )
}
