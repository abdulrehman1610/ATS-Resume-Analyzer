import { motion } from 'framer-motion'
import { Check, FileText, ListOrdered, ScanSearch, Upload } from 'lucide-react'
import { Link } from 'react-router-dom'
import FixRow from '../ats/FixRow'
import ScoreBreakdownRow from '../ats/ScoreBreakdownRow'
import { EASE_OUT_EXPO } from '../motion/easing'
import { ScrollReveal } from '../motion/MotionPrimitives'
import OverlayCard from '../ui/OverlayCard'
import PillButton from '../ui/PillButton'

const TRIO_ICONS = [
  { Icon: Upload, bg: 'bg-[var(--color-brand)]', delay: 0.05 },
  { Icon: ScanSearch, bg: 'bg-[var(--color-ink)]', delay: 0.14 },
  { Icon: Check, bg: 'bg-[var(--color-success)]', delay: 0.23 },
]

export default function WorkflowModesSection() {
  return (
    <section
      aria-label="Workflow and analysis modes"
      className="grid grid-cols-1 items-center gap-7 px-0 sm:px-4 lg:grid-cols-[1fr_1.1fr] lg:gap-12 lg:px-12"
    >
      {/* Left column: overlapping 3-icon trio, heading, copy, CTA, 2 mode cards */}
      <ScrollReveal className="flex flex-col items-start gap-5 lg:gap-6">
        <div className="flex items-center -space-x-2.5" aria-hidden="true">
          {TRIO_ICONS.map(({ Icon, bg, delay }, idx) => (
            <motion.span
              key={idx}
              initial={{ opacity: 0, scale: 0.75, x: -8 }}
              whileInView={{ opacity: 1, scale: 1, x: 0 }}
              viewport={{ once: true, amount: 0.4 }}
              transition={{ duration: 0.45, delay, ease: EASE_OUT_EXPO }}
              className={`flex h-11 w-11 items-center justify-center rounded-full border-2 border-[var(--color-bg)] ${bg} text-white`}
            >
              <Icon className="h-4 w-4" strokeWidth={2.2} />
            </motion.span>
          ))}
        </div>

        <h2 className="text-[34px] leading-[1.1] font-bold tracking-[-0.025em] text-[var(--color-ink)] sm:text-[42px] lg:text-[44px]">
          Upload. Analyze. Fix.
        </h2>

        <p className="max-w-[500px] text-[15px] leading-relaxed text-[var(--color-text-secondary)] sm:text-base">
          Upload a PDF or DOCX resume and paste any target job description. Inspect every matched
          skill, recoverable formatting deduction, and tailored bullet rewrite—or rank an entire
          candidate batch.
        </p>

        <PillButton to="/analyze" variant="primary" size="md" className="w-full sm:w-auto">
          Analyze my resume
        </PillButton>

        <div className="grid w-full grid-cols-1 gap-3 pt-1 sm:grid-cols-2 sm:gap-4 sm:pt-2">
          <Link
            to="/analyze"
            className="group flex flex-col items-start gap-3 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-4.5 transition-all duration-200 hover:-translate-y-1 hover:border-[var(--color-brand)] hover:shadow-[var(--shadow-card)] sm:p-5"
          >
            <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-[var(--color-brand-soft)] text-[var(--color-brand)] transition-transform duration-200 group-hover:scale-105">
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
            className="group flex flex-col items-start gap-3 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-4.5 transition-all duration-200 hover:-translate-y-1 hover:border-[var(--color-brand)] hover:shadow-[var(--shadow-card)] sm:p-5"
          >
            <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-[var(--color-brand-soft)] text-[var(--color-brand)] transition-transform duration-200 group-hover:scale-105">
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
      </ScrollReveal>

      {/* Right column: large soft-blue results visual + dark overlay card */}
      <ScrollReveal
        delay={0.12}
        className="relative flex flex-col justify-between gap-3.5 rounded-[28px] border border-[var(--color-border)] bg-[var(--color-brand-soft)] p-3 sm:gap-6 sm:p-7"
      >
        <div className="rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-4 shadow-[var(--shadow-card)] sm:p-6">
          <div className="flex flex-col justify-between gap-1 border-b border-[var(--color-border)] pb-3.5 sm:flex-row sm:items-center sm:gap-2 sm:pb-4">
            <span className="text-[13px] font-semibold text-[var(--color-ink)] sm:text-sm">
              Junior Data Scientist · Amina_Tariq_Resume.pdf
            </span>
            <span className="font-mono-num text-[13px] font-bold text-[var(--color-brand)] sm:text-sm">
              72 / 100 · 4 fixes (+16)
            </span>
          </div>

          <div className="mt-4 flex flex-col gap-3.5 sm:mt-5 sm:gap-4">
            <ScoreBreakdownRow label="Skills match" score={26} max={35} tone="brand" />
            <ScoreBreakdownRow label="Semantic relevance" score={18} max={25} tone="brand" />
            <ScoreBreakdownRow label="ATS format compliance" score={13} max={20} tone="penalty" />
          </div>

          <div className="mt-4 sm:mt-5">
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
      </ScrollReveal>
    </section>
  )
}
