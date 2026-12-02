import { AnimatePresence, motion, useMotionValue, useSpring, useTransform } from 'framer-motion'
import { ArrowUpRight, FileCheck, Menu, X } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { SAMPLE_ANALYSES } from '../../data/samples'
import { EASE_OUT_EXPO } from '../motion/easing'
import { CountUpNumber } from '../motion/MotionPrimitives'
import PillButton from '../ui/PillButton'

const HERO_NOTCH_PATH =
  'M0 28q0-5.57 2.131-10.715 2.132-5.146 6.07-9.084 3.938-3.938 9.084-6.07 5.145-2.131 10.715-2.131h496q5.172 0 9.95 1.979 4.778 1.979 8.435 5.636 3.657 3.657 5.636 8.435 1.979 4.778 1.979 9.95 0 5.172 1.979 9.95 1.979 4.778 5.636 8.435 3.657 3.657 8.435 5.636 4.778 1.979 9.95 1.979h240q5.172 0 9.95-1.979 4.778-1.979 8.435-5.636 3.657-3.657 5.636-8.435 1.979-4.778 1.979-9.95 0-5.172 1.979-9.95 1.979-4.778 5.636-8.435 3.657-3.657 8.435-5.636 4.778-1.979 9.95-1.979h496q5.569 0 10.715 2.131 5.146 2.132 9.084 6.07 3.938 3.938 6.07 9.084 2.131 5.145 2.131 10.715v334.17q-.001 3.775-1.52 7.231-1.518 3.457-4.297 6.012-2.778 2.555-6.35 3.778-3.571 1.224-7.333 .909-6.265-.513-12.21 1.533-5.944 2.045-10.567 6.305-4.623 4.26-7.147 10.018-2.524 5.758-2.523 12.044-.001 6.286 2.523 12.044 2.524 5.758 7.147 10.018 4.623 4.26 10.567 6.305 5.945 2.046 12.21 1.533 3.762-.315 7.333 .909 3.572 1.223 6.35 3.778 2.779 2.555 4.297 6.012 1.519 3.456 1.52 7.231v334.17q0 5.569-2.131 10.715-2.132 5.146-6.07 9.084-3.938 3.938-9.084 6.07-5.146 2.131-10.715 2.131h-1336q-5.57 0-10.715-2.131-5.146-2.132-9.084-6.07-3.938-3.938-6.07-9.084-2.131-5.146-2.131-10.715v-334.17q.002-3.775 1.52-7.231 1.518-3.457 4.297-6.012 2.779-2.555 6.35-3.778 3.571-1.224 7.333-.909 6.265 .513 12.21-1.533 5.944-2.045 10.567-6.305 4.623-4.26 7.147-10.018 2.524-5.758 2.524-12.044 0-6.286-2.524-12.044-2.524-5.758-7.147-10.018-4.623-4.26-10.567-6.305-5.945-2.046-12.21-1.533-3.762 .315-7.333-.909-3.571-1.223-6.35-3.778-2.779-2.555-4.297-6.012-1.518-3.456-1.52-7.231z'

const PARALLAX_SPRING = { stiffness: 120, damping: 24, mass: 0.6 }

export default function HeroSection() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const sample = SAMPLE_ANALYSES[0]

  // Normalized cursor position (-0.5 to 0.5) for subtle GPU parallax
  const mouseX = useMotionValue(0)
  const mouseY = useMotionValue(0)
  const smoothX = useSpring(mouseX, PARALLAX_SPRING)
  const smoothY = useSpring(mouseY, PARALLAX_SPRING)

  const bgX = useTransform(smoothX, [-0.5, 0.5], [10, -10])
  const bgY = useTransform(smoothY, [-0.5, 0.5], [6, -6])
  const textX = useTransform(smoothX, [-0.5, 0.5], [5, -5])
  const textY = useTransform(smoothY, [-0.5, 0.5], [3, -3])
  const handX = useTransform(smoothX, [-0.5, 0.5], [-12, 12])
  const handY = useTransform(smoothY, [-0.5, 0.5], [-7, 7])
  const cardX = useTransform(smoothX, [-0.5, 0.5], [-8, 8])
  const cardY = useTransform(smoothY, [-0.5, 0.5], [-5, 5])

  const handleMouseMove = (event) => {
    const rect = event.currentTarget.getBoundingClientRect()
    mouseX.set((event.clientX - rect.left) / rect.width - 0.5)
    mouseY.set((event.clientY - rect.top) / rect.height - 0.5)
  }

  const handleMouseLeave = () => {
    mouseX.set(0)
    mouseY.set(0)
  }

  return (
    <section aria-label="Hero" className="w-full">
      {/* Desktop notched hero (1024px+) */}
      <motion.div
        initial={{ opacity: 0, scale: 0.99 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.55, ease: EASE_OUT_EXPO }}
        onMouseMove={handleMouseMove}
        onMouseLeave={handleMouseLeave}
        className="relative hidden aspect-[1392/820] w-full select-none lg:block"
      >
        {/* Unified 4-layer knockout SVG keeps background, solid headline, hand cutout, and stroke outline locked in exact registration */}
        <svg
          viewBox="0 0 1392 820"
          preserveAspectRatio="xMidYMid meet"
          className="h-full w-full"
          role="img"
          aria-label="Know your score — hand holding resumes against blue sky with outline knockout text"
        >
          <defs>
            <clipPath id="hero-notch-clip">
              <path d={HERO_NOTCH_PATH} />
            </clipPath>
          </defs>

          {/* Base notched frame */}
          <path d={HERO_NOTCH_PATH} fill="#2563EB" />

          <g clipPath="url(#hero-notch-clip)">
            {/* Layer 1: Sky & clouds background with gentle settle + depth parallax */}
            <motion.g
              style={{ x: bgX, y: bgY }}
              initial={{ opacity: 0, scale: 1.05 }}
              animate={{ opacity: 1, scale: 1.02 }}
              transition={{ duration: 0.9, ease: EASE_OUT_EXPO }}
            >
              <image
                href="/images/hero-bg.jpg?v=3"
                x="-39.27"
                y="0"
                width="1470.54"
                height="820"
                preserveAspectRatio="xMidYMid slice"
              />
            </motion.g>

            {/* Layer 2: Solid white display headline behind hand & resumes */}
            <motion.g style={{ x: textX, y: textY }}>
              <motion.text
                x="696"
                y="292"
                textAnchor="middle"
                fill="#FFFFFF"
                fontFamily="'Anton', Impact, 'Arial Narrow', sans-serif"
                fontSize="182"
                letterSpacing="1.5"
                initial={{ opacity: 0, y: 46 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.72, delay: 0.12, ease: EASE_OUT_EXPO }}
              >
                KNOW YOUR SCORE
              </motion.text>
            </motion.g>

            {/* Layer 3: Foreground cutout of hand holding fanned resumes — rises in, then gently floats */}
            <motion.g style={{ x: handX, y: handY }}>
              <motion.g
                initial={{ opacity: 0, y: 74 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.85, delay: 0.22, ease: EASE_OUT_EXPO }}
              >
                <motion.g
                  animate={{ y: [12, 4, 12] }}
                  transition={{
                    duration: 5.8,
                    delay: 1.05,
                    repeat: Infinity,
                    ease: 'easeInOut',
                  }}
                >
                  <image
                    href="/images/hero-hand-cutout.png?v=3"
                    x="-39.27"
                    y="0"
                    width="1470.54"
                    height="820"
                    preserveAspectRatio="xMidYMid slice"
                  />
                </motion.g>
              </motion.g>
            </motion.g>

            {/* Layer 4: Outline-only stroke above the hand/resumes — locked identically to Layer 2 */}
            <motion.g style={{ x: textX, y: textY }}>
              <motion.text
                x="696"
                y="292"
                textAnchor="middle"
                fill="none"
                stroke="#FFFFFF"
                strokeWidth="2.4"
                strokeLinejoin="round"
                fontFamily="'Anton', Impact, 'Arial Narrow', sans-serif"
                fontSize="182"
                letterSpacing="1.5"
                initial={{ opacity: 0, y: 46 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.72, delay: 0.12, ease: EASE_OUT_EXPO }}
              >
                KNOW YOUR SCORE
              </motion.text>
            </motion.g>
          </g>
        </svg>

        {/* Top center brand inside the white cutout notch */}
        <motion.div
          initial={{ opacity: 0, y: -12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45, delay: 0.08, ease: EASE_OUT_EXPO }}
          className="absolute top-[1.5%] left-1/2 z-10 -translate-x-1/2"
        >
          <Link
            to="/"
            className="group flex items-center gap-2 text-sm font-bold tracking-[-0.01em] text-[var(--color-ink)]"
          >
            <span className="flex h-6 w-6 items-center justify-center rounded-[6px] bg-[var(--color-brand)] text-white transition-transform duration-200 group-hover:scale-105">
              <FileCheck className="h-3.5 w-3.5" strokeWidth={2.3} />
            </span>
            <span className="whitespace-nowrap">ATS Resume Analyzer</span>
          </Link>
        </motion.div>

        {/* Floating left nav */}
        <motion.nav
          aria-label="Hero left navigation"
          initial={{ opacity: 0, y: -12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45, delay: 0.1, ease: EASE_OUT_EXPO }}
          className="absolute top-[2%] left-[2.3%] z-10 flex items-center gap-6"
        >
          <Link
            to="/"
            className="rounded-full border border-[var(--color-glass-border)] bg-[var(--color-glass-bg)] px-4 py-2 text-sm font-semibold text-white backdrop-blur-sm transition-colors hover:bg-white/20"
          >
            Home
          </Link>
          <Link
            to="/how-it-works"
            className="text-sm font-medium text-white/85 transition-colors hover:text-white"
          >
            How scoring works
          </Link>
        </motion.nav>

        {/* Floating right nav */}
        <motion.div
          initial={{ opacity: 0, y: -12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45, delay: 0.12, ease: EASE_OUT_EXPO }}
          className="absolute top-[1.8%] right-[2.3%] z-10 flex items-center gap-6"
        >
          <Link
            to="/evaluation"
            className="text-sm font-medium text-white/85 transition-colors hover:text-white"
          >
            Evaluation
          </Link>
          <PillButton to="/analyze" variant="secondary" size="sm" className="h-[38px] px-5">
            Analyze resume
          </PillButton>
        </motion.div>

        {/* Left supporting copy + white pill CTA */}
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.34, ease: EASE_OUT_EXPO }}
          className="absolute top-[56.5%] left-[5.2%] z-10 flex max-w-[310px] flex-col items-start gap-5"
        >
          <p className="text-[17px] leading-[1.5] font-semibold text-white drop-shadow-[0_2px_10px_rgba(11,11,15,0.65)]">
            Score your resume against any job description across five weighted criteria — every
            point explained, never guessed.
          </p>
          <PillButton
            to="/analyze"
            variant="secondary"
            size="md"
            className="h-[44px] px-6 shadow-[var(--shadow-card)]"
          >
            Analyze resume
          </PillButton>
        </motion.div>

        {/* Right floating score badge + format penalty pill */}
        <motion.div
          style={{ x: cardX, y: cardY }}
          className="absolute top-[56.5%] right-[5.2%] z-10 flex flex-col items-end gap-3"
        >
          <motion.div
            initial={{ opacity: 0, x: 26, scale: 0.96 }}
            animate={{ opacity: 1, x: 0, scale: 1 }}
            transition={{ duration: 0.58, delay: 0.4, ease: EASE_OUT_EXPO }}
            className="rounded-[20px] border-2 border-white bg-[var(--color-ink)] px-4 py-3 text-white shadow-[var(--shadow-overlay)]"
          >
            <div className="flex items-end gap-1.5">
              <CountUpNumber
                value={sample.overallScore}
                delay={0.45}
                duration={0.9}
                className="font-mono-num text-[32px] leading-none font-bold"
              />
              <span className="font-mono-num pb-0.5 text-sm font-medium text-white/80">/ 100</span>
            </div>
            <div className="font-mono-num mt-1.5 text-xs font-medium text-[var(--color-brand-tint)]">
              {sample.heroBadgeSummary}
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, x: 22 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.52, delay: 0.52, ease: EASE_OUT_EXPO }}
            className="rounded-xl border border-[var(--color-penalty)] bg-[var(--color-penalty-soft)] px-4 py-2 shadow-[var(--shadow-card)]"
          >
            <div className="font-mono-num text-xs font-bold text-[var(--color-penalty)]">
              {sample.heroPenaltyPill}
            </div>
            <motion.div
              initial={{ scaleX: 0 }}
              animate={{ scaleX: 1 }}
              transition={{ duration: 0.55, delay: 0.72, ease: EASE_OUT_EXPO }}
              style={{ transformOrigin: 'left' }}
              className="mt-1.5 h-0.5 w-full rounded-full bg-[var(--color-penalty)]"
            />
          </motion.div>
        </motion.div>

        {/* Bottom-right sample caption card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.55, delay: 0.6, ease: EASE_OUT_EXPO }}
          className="absolute right-[5.2%] bottom-[4.2%] z-10 w-[356px]"
        >
          <Link
            to={`/results?sample=${sample.id}`}
            className="group flex items-center justify-between gap-4 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] px-5 py-4 shadow-[var(--shadow-overlay)] transition-all duration-200 hover:-translate-y-1"
          >
            <div className="min-w-0">
              <div className="truncate text-sm font-semibold text-[var(--color-ink)]">
                {sample.heroCaption}
              </div>
              <div className="mt-0.5 truncate text-xs text-[var(--color-text-secondary)]">
                {sample.heroSummary}
              </div>
            </div>
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[var(--color-brand-soft)] text-[var(--color-brand)] transition-colors group-hover:bg-[var(--color-brand-tint)]">
              <ArrowUpRight
                className="h-4 w-4 transition-transform duration-200 group-hover:translate-x-0.5 group-hover:-translate-y-0.5"
                strokeWidth={2.2}
              />
            </span>
          </Link>
        </motion.div>
      </motion.div>

      {/* Responsive Mobile & Tablet Hero (390px – 1023px) */}
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: EASE_OUT_EXPO }}
        className="relative overflow-hidden rounded-[28px] bg-[var(--color-brand)] text-white lg:hidden"
      >
        <img
          src="/images/hero-bg.jpg?v=3"
          alt=""
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 h-full w-full object-cover object-center opacity-90"
        />

        <div className="relative z-10 flex flex-col gap-6 p-4 sm:p-6">
          {/* Floating white mobile pill nav */}
          <div className="flex items-center justify-between gap-2 rounded-full border border-[var(--color-border)] bg-[var(--color-surface)] px-3.5 py-2 text-[var(--color-ink)] shadow-[var(--shadow-card)]">
            <Link to="/" className="flex items-center gap-2 text-xs font-bold sm:text-sm">
              <span className="flex h-6 w-6 items-center justify-center rounded-md bg-[var(--color-brand)] text-white">
                <FileCheck className="h-3.5 w-3.5" strokeWidth={2.2} />
              </span>
              <span>ATS Resume Analyzer</span>
            </Link>
            <button
              type="button"
              onClick={() => setMobileMenuOpen((v) => !v)}
              aria-label="Toggle navigation menu"
              className="flex h-8 w-8 cursor-pointer items-center justify-center rounded-full border border-[var(--color-border)] transition-transform active:scale-95"
            >
              {mobileMenuOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
            </button>
          </div>

          <AnimatePresence>
            {mobileMenuOpen && (
              <motion.div
                initial={{ opacity: 0, y: -8, scale: 0.98 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: -8, scale: 0.98 }}
                transition={{ duration: 0.2, ease: EASE_OUT_EXPO }}
                className="flex flex-col gap-1 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-3 text-[var(--color-ink)] shadow-[var(--shadow-card)]"
              >
                <Link
                  to="/"
                  onClick={() => setMobileMenuOpen(false)}
                  className="rounded-xl px-3 py-2 text-sm font-semibold text-[var(--color-brand)]"
                >
                  Home
                </Link>
                <Link
                  to="/how-it-works"
                  onClick={() => setMobileMenuOpen(false)}
                  className="rounded-xl px-3 py-2 text-sm text-[var(--color-text-secondary)]"
                >
                  How scoring works
                </Link>
                <Link
                  to="/evaluation"
                  onClick={() => setMobileMenuOpen(false)}
                  className="rounded-xl px-3 py-2 text-sm text-[var(--color-text-secondary)]"
                >
                  Evaluation
                </Link>
                <Link
                  to="/rank"
                  onClick={() => setMobileMenuOpen(false)}
                  className="rounded-xl px-3 py-2 text-sm text-[var(--color-text-secondary)]"
                >
                  Rank resumes
                </Link>
                <PillButton to="/analyze" variant="primary" className="mt-1 w-full">
                  Analyze resume
                </PillButton>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Knockout visual stage */}
          <div className="relative mx-auto aspect-[16/10] w-full max-w-[540px] overflow-hidden rounded-[20px]">
            <svg viewBox="0 0 1024 571" className="h-full w-full" aria-label="Know your score">
              <motion.text
                x="512"
                y="210"
                textAnchor="middle"
                fill="#FFFFFF"
                fontFamily="'Anton', Impact, 'Arial Narrow', sans-serif"
                fontSize="126"
                letterSpacing="1.5"
                initial={{ opacity: 0, y: 36 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.65, delay: 0.1, ease: EASE_OUT_EXPO }}
              >
                KNOW YOUR SCORE
              </motion.text>
              <motion.g
                initial={{ opacity: 0, y: 54 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.75, delay: 0.2, ease: EASE_OUT_EXPO }}
              >
                <motion.g
                  animate={{ y: [8, 2, 8] }}
                  transition={{ duration: 5.5, delay: 0.95, repeat: Infinity, ease: 'easeInOut' }}
                >
                  <image href="/images/hero-hand-cutout.png?v=3" width="1024" height="571" />
                </motion.g>
              </motion.g>
              <motion.text
                x="512"
                y="210"
                textAnchor="middle"
                fill="none"
                stroke="#FFFFFF"
                strokeWidth="2.2"
                fontFamily="'Anton', Impact, 'Arial Narrow', sans-serif"
                fontSize="126"
                letterSpacing="1.5"
                initial={{ opacity: 0, y: 36 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.65, delay: 0.1, ease: EASE_OUT_EXPO }}
              >
                KNOW YOUR SCORE
              </motion.text>
            </svg>
          </div>

          <motion.div
            initial={{ opacity: 0, y: 18 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.55, delay: 0.3, ease: EASE_OUT_EXPO }}
            className="flex flex-col gap-4"
          >
            <p className="text-base leading-relaxed font-semibold text-white drop-shadow-[0_2px_6px_rgba(11,11,15,0.45)]">
              Score your resume against any job description across five weighted criteria — every
              point explained, never guessed.
            </p>

            <div className="flex flex-wrap items-center gap-3">
              <PillButton to="/analyze" variant="secondary" size="md">
                Analyze resume
              </PillButton>
              <div className="inline-flex items-center gap-2 rounded-full bg-[var(--color-ink)] px-3.5 py-2 font-mono-num text-xs font-bold text-white">
                <span>
                  <CountUpNumber value={sample.overallScore} delay={0.35} /> / 100
                </span>
                <span className="text-[var(--color-brand-tint)]">{sample.heroBadgeSummary}</span>
              </div>
            </div>

            <Link
              to={`/results?sample=${sample.id}`}
              className="flex items-center justify-between gap-3 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] px-4 py-3 text-[var(--color-ink)] shadow-[var(--shadow-card)] transition-transform active:scale-[0.99]"
            >
              <div className="min-w-0">
                <div className="truncate text-xs font-semibold sm:text-sm">
                  {sample.heroCaption}
                </div>
                <div className="truncate text-[11px] text-[var(--color-text-secondary)]">
                  {sample.heroSummary}
                </div>
              </div>
              <ArrowUpRight className="h-4 w-4 shrink-0 text-[var(--color-brand)]" />
            </Link>
          </motion.div>
        </div>
      </motion.div>
    </section>
  )
}
