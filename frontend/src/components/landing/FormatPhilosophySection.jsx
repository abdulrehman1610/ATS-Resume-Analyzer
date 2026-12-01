import { motion } from 'framer-motion'
import { EASE_OUT_EXPO } from '../motion/easing'
import { ScrollReveal } from '../motion/MotionPrimitives'
import PillButton from '../ui/PillButton'
import StatBlock from '../ui/StatBlock'
import TagPill from '../ui/TagPill'

export default function FormatPhilosophySection() {
  return (
    <section
      aria-label="Format check and scoring philosophy"
      className="grid grid-cols-1 items-start gap-10 px-2 sm:px-6 lg:grid-cols-[480px_1fr] lg:gap-16 lg:px-12"
    >
      {/* Left: ATS Parser View close-up + caption + Try a sample */}
      <ScrollReveal className="flex flex-col items-start gap-5">
        <div className="w-full rounded-[20px] bg-[var(--color-ink)] p-5 text-white shadow-[var(--shadow-card)] transition-transform duration-300 hover:-translate-y-1 sm:p-6">
          <div className="flex items-center justify-between gap-3">
            <span className="font-mono-num text-[11px] font-semibold tracking-wider text-white/80">
              ATS PARSER VIEW · FORMAT CHECK
            </span>
            <span className="font-mono-num rounded-full bg-[var(--color-penalty)] px-2.5 py-1 text-[11px] font-bold text-white">
              13 / 20 (-7)
            </span>
          </div>

          <div className="mt-4 rounded-xl border-2 border-[var(--color-penalty)] bg-[var(--color-surface)] p-4">
            <div className="font-mono-num text-[11px] font-bold tracking-wide text-[var(--color-penalty)]">
              EXTRACTED TEXT STREAM (2-COL SKILLS)
            </div>
            <p className="font-mono-num mt-2 text-xs leading-relaxed text-[var(--color-ink)]">
              Python scikit-learn Pandas NumPy SQL PostgreSQL Tableau Git
            </p>
            <motion.div
              initial={{ scaleX: 0 }}
              whileInView={{ scaleX: 1 }}
              viewport={{ once: true, amount: 0.4 }}
              transition={{ duration: 0.65, delay: 0.2, ease: EASE_OUT_EXPO }}
              style={{ transformOrigin: 'left' }}
              className="my-2.5 h-0.5 w-full rounded-full bg-[var(--color-penalty)]"
            />
            <p className="text-xs font-medium text-[var(--color-penalty)]">
              Columns merged across horizontal line break (-5 pts)
            </p>
          </div>

          <div className="mt-3 flex items-center justify-between gap-3 rounded-lg border border-[var(--color-glass-border)] bg-[var(--color-glass-bg)] px-3.5 py-2.5">
            <span className="text-xs text-white">Contact email inside PDF header box</span>
            <span className="font-mono-num text-xs font-bold text-[var(--color-penalty-tint)]">
              -2
            </span>
          </div>
        </div>

        <p className="text-sm leading-relaxed text-[var(--color-text-secondary)]">
          Inspect how automated parsers actually read your layout, headings, and columns—so hidden
          formatting bugs never silently sink an otherwise strong application.
        </p>

        <PillButton to="/results?sample=junior-ds" variant="primary" size="md">
          Try a sample
        </PillButton>
      </ScrollReveal>

      {/* Right: Tag + two-tone headline + two stats */}
      <ScrollReveal delay={0.12} className="flex flex-col items-start gap-7 lg:pt-2">
        <TagPill tone="neutral">Explained, not guessed</TagPill>

        <h2 className="text-3xl leading-[1.12] font-semibold tracking-[-0.025em] sm:text-[44px]">
          <span className="block text-[var(--color-ink)]">Build a resume an ATS can read</span>
          <span className="block text-[var(--color-text-muted)]">
            and a recruiter wants to read
          </span>
        </h2>

        <div className="grid w-full grid-cols-1 gap-6 border-t border-[var(--color-border)] pt-7 sm:grid-cols-2 sm:gap-8">
          <StatBlock
            value="100 pts"
            title="100 points, every one explained"
            caption="Every deduction links directly to the missing skill, keyword gap, or layout rule."
          />
          <StatBlock
            value="5"
            title="5 components"
            caption="Skills 35, semantic relevance 25, experience 15, education 5, ATS format 20."
          />
        </div>
      </ScrollReveal>
    </section>
  )
}
