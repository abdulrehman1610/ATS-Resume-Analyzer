import { motion } from 'framer-motion'
import { EASE_OUT_EXPO } from '../motion/easing'
import { ScrollReveal } from '../motion/MotionPrimitives'
import PillButton from '../ui/PillButton'
import StatBlock from '../ui/StatBlock'
import TagPill from '../ui/TagPill'

function ParserViewCard() {
  return (
    <div className="w-full rounded-[20px] bg-[var(--color-ink)] p-5 text-white shadow-[var(--shadow-card)] transition-transform duration-300 hover:-translate-y-1 sm:p-6">
      <div className="flex items-center justify-between gap-3">
        <span className="font-mono-num text-[10px] font-semibold tracking-wider text-white/80 sm:text-[11px]">
          ATS PARSER VIEW · FORMAT CHECK
        </span>
        <span className="font-mono-num shrink-0 rounded-full bg-[var(--color-penalty)] px-2.5 py-1 text-[10px] font-bold text-white sm:text-[11px]">
          13 / 20 (-7)
        </span>
      </div>

      <div className="mt-4 rounded-xl border-2 border-[var(--color-penalty)] bg-[var(--color-surface)] p-4">
        <div className="font-mono-num text-[10px] font-bold tracking-wide text-[var(--color-penalty)] sm:text-[11px]">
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
        <span className="font-mono-num shrink-0 text-xs font-bold text-[var(--color-penalty-tint)]">
          -2
        </span>
      </div>
    </div>
  )
}

export default function FormatPhilosophySection() {
  return (
    <section aria-label="Format check and scoring philosophy" className="w-full px-0 sm:px-4 lg:px-12">
      {/* Mobile / Tablet Reading Flow (< 1024px), inspired by Mobile.html */}
      <ScrollReveal className="flex flex-col items-start gap-5 lg:hidden">
        <TagPill tone="neutral">Explained, not guessed</TagPill>

        <h2 className="text-[28px] leading-[1.14] font-semibold tracking-[-0.02em] sm:text-[36px]">
          <span className="block text-[var(--color-ink)]">Build a resume an ATS can read</span>
          <span className="block text-[var(--color-text-muted)]">
            and a recruiter wants to read.
          </span>
        </h2>

        <p className="text-sm leading-relaxed text-[var(--color-text-secondary)]">
          Inspect how automated parsers actually read your layout, headings, and columns—so hidden
          formatting bugs never silently sink an otherwise strong application.
        </p>

        <ParserViewCard />

        <PillButton to="/results?sample=junior-ds" variant="primary" size="md" className="w-full sm:w-auto">
          Try a sample
        </PillButton>

        <div className="flex w-full flex-col gap-4 border-t border-[var(--color-border)] pt-5 sm:grid sm:grid-cols-2 sm:gap-6">
          <StatBlock
            value="100 pts"
            title="100 points, every one explained"
            caption="Every deduction links directly to the missing skill, keyword gap, or layout rule."
          />
          <div className="border-t border-[var(--color-border)] pt-4 sm:border-t-0 sm:pt-0">
            <StatBlock
              value="5"
              title="5 components"
              caption="Skills 35, semantic relevance 25, experience 15, education 5, ATS format 20."
            />
          </div>
        </div>
      </ScrollReveal>

      {/* Desktop 2-Column Layout (1024px+) */}
      <div className="hidden items-start gap-16 lg:grid lg:grid-cols-[minmax(440px,0.85fr)_1.15fr]">
        <ScrollReveal className="flex flex-col items-start gap-5">
          <ParserViewCard />

          <p className="text-sm leading-relaxed text-[var(--color-text-secondary)]">
            Inspect how automated parsers actually read your layout, headings, and columns—so
            hidden formatting bugs never silently sink an otherwise strong application.
          </p>

          <PillButton to="/results?sample=junior-ds" variant="primary" size="md">
            Try a sample
          </PillButton>
        </ScrollReveal>

        <ScrollReveal delay={0.12} className="flex flex-col items-start gap-7 pt-2">
          <TagPill tone="neutral">Explained, not guessed</TagPill>

          <h2 className="text-[44px] leading-[1.12] font-semibold tracking-[-0.025em]">
            <span className="block text-[var(--color-ink)]">Build a resume an ATS can read</span>
            <span className="block text-[var(--color-text-muted)]">
              and a recruiter wants to read
            </span>
          </h2>

          <div className="grid w-full grid-cols-2 gap-8 border-t border-[var(--color-border)] pt-7">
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
      </div>
    </section>
  )
}
