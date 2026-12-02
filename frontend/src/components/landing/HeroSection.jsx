import { motion, useMotionValue, useSpring, useTransform } from 'framer-motion'
import { ArrowUpRight } from 'lucide-react'
import { Link } from 'react-router-dom'
import { SAMPLE_ANALYSES } from '../../data/samples'
import { EASE_OUT_EXPO } from '../motion/easing'
import { CountUpNumber } from '../motion/MotionPrimitives'
import PillButton from '../ui/PillButton'

const HERO_NOTCH_PATH =
  'M0 28q0-5.57 2.131-10.715 2.132-5.146 6.07-9.084 3.938-3.938 9.084-6.07 5.145-2.131 10.715-2.131h496q5.172 0 9.95 1.979 4.778 1.979 8.435 5.636 3.657 3.657 5.636 8.435 1.979 4.778 1.979 9.95 0 5.172 1.979 9.95 1.979 4.778 5.636 8.435 3.657 3.657 8.435 5.636 4.778 1.979 9.95 1.979h240q5.172 0 9.95-1.979 4.778-1.979 8.435-5.636 3.657-3.657 5.636-8.435 1.979-4.778 1.979-9.95 0-5.172 1.979-9.95 1.979-4.778 5.636-8.435 3.657-3.657 8.435-5.636 4.778-1.979 9.95-1.979h496q5.569 0 10.715 2.131 5.146 2.132 9.084 6.07 3.938 3.938 6.07 9.084 2.131 5.145 2.131 10.715v334.17q-.001 3.775-1.52 7.231-1.518 3.457-4.297 6.012-2.778 2.555-6.35 3.778-3.571 1.224-7.333 .909-6.265-.513-12.21 1.533-5.944 2.045-10.567 6.305-4.623 4.26-7.147 10.018-2.524 5.758-2.523 12.044-.001 6.286 2.523 12.044 2.524 5.758 7.147 10.018 4.623 4.26 10.567 6.305 5.945 2.046 12.21 1.533 3.762-.315 7.333 .909 3.572 1.223 6.35 3.778 2.779 2.555 4.297 6.012 1.519 3.456 1.52 7.231v334.17q0 5.569-2.131 10.715-2.132 5.146-6.07 9.084-3.938 3.938-9.084 6.07-5.146 2.131-10.715 2.131h-1336q-5.57 0-10.715-2.131-5.146-2.132-9.084-6.07-3.938-3.938-6.07-9.084-2.131-5.146-2.131-10.715v-334.17q.002-3.775 1.52-7.231 1.518-3.457 4.297-6.012 2.779-2.555 6.35-3.778 3.571-1.224 7.333-.909 6.265 .513 12.21-1.533 5.944-2.045 10.567-6.305 4.623-4.26 7.147-10.018 2.524-5.758 2.524-12.044 0-6.286-2.524-12.044-2.524-5.758-7.147-10.018-4.623-4.26-10.567-6.305-5.945-2.046-12.21-1.533-3.762 .315-7.333-.909-3.571-1.223-6.35-3.778-2.779-2.555-4.297-6.012-1.518-3.456-1.52-7.231z'

const PARALLAX_SPRING = { stiffness: 120, damping: 24, mass: 0.6 }

export default function HeroSection() {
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
      {/* Desktop notched hero (1024px+) — top navigation is provided by the persistent global PillNav */}
      <motion.div
        initial={{ opacity: 0, scale: 0.99 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.55, ease: EASE_OUT_EXPO }}
        onMouseMove={handleMouseMove}
        onMouseLeave={handleMouseLeave}
        className="relative hidden aspect-[1392/820] w-full select-none lg:block"
      >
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

      {/* Responsive Mobile & Tablet Hero (390px – 1023px), inspired by Mobile.html + primary design */}
      <div className="flex flex-col gap-5 lg:hidden">
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, ease: EASE_OUT_EXPO }}
          className="relative overflow-hidden rounded-[28px] bg-[var(--color-brand)] text-white shadow-[var(--shadow-card)]"
        >
          <img
            src="/images/hero-bg.jpg?v=3"
            alt=""
            aria-hidden="true"
            className="pointer-events-none absolute inset-0 h-full w-full object-cover object-center"
          />

          <div className="relative z-10 flex flex-col pt-[74px]">
            {/* Upper copy & dual CTAs (clears the floating top-bar PillNav) */}
            <div className="flex flex-col gap-4 px-4 sm:px-6">
              <motion.h1
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: 0.08, ease: EASE_OUT_EXPO }}
                className="font-display text-[58px] leading-[0.94] tracking-[0.015em] text-white drop-shadow-[0_2px_8px_rgba(11,11,15,0.28)] sm:text-[74px]"
              >
                KNOW YOUR SCORE
              </motion.h1>

              <motion.p
                initial={{ opacity: 0, y: 16 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.55, delay: 0.16, ease: EASE_OUT_EXPO }}
                className="max-w-[440px] text-[15px] leading-[1.48] font-medium text-white drop-shadow-[0_1px_4px_rgba(11,11,15,0.45)] sm:text-base"
              >
                Score your resume against any job description across five weighted criteria — every
                point explained, never guessed.
              </motion.p>

              <motion.div
                initial={{ opacity: 0, y: 14 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: 0.24, ease: EASE_OUT_EXPO }}
                className="flex items-center gap-2.5 pt-1"
              >
                <PillButton
                  to="/analyze"
                  variant="secondary"
                  size="md"
                  className="h-[46px] flex-1 shadow-[var(--shadow-card)]"
                >
                  Analyze resume
                </PillButton>
                <Link
                  to={`/results?sample=${sample.id}`}
                  className="inline-flex h-[46px] flex-1 items-center justify-center rounded-full border border-white/35 bg-white/15 px-4 text-sm font-semibold text-white backdrop-blur-md transition-all duration-200 hover:-translate-y-0.5 hover:bg-white/25 active:scale-[0.97]"
                >
                  Try a sample
                </Link>
              </motion.div>
            </div>

            {/* Bottom Visual Stage: floating score badge & penalty pill + mobile hand-holding-resumes cutout */}
            <div className="relative mt-2 h-[320px] w-full overflow-hidden sm:h-[390px]">
              {/* Score Callout Group (top-left of visual stage) */}
              <div className="absolute top-3 left-4 z-10 flex flex-col items-start gap-2 sm:top-5 sm:left-6">
                <motion.div
                  initial={{ opacity: 0, x: -16, scale: 0.96 }}
                  animate={{ opacity: 1, x: 0, scale: 1 }}
                  transition={{ duration: 0.55, delay: 0.3, ease: EASE_OUT_EXPO }}
                  className="rounded-[20px] border-2 border-white bg-[var(--color-ink)] px-3.5 py-2.5 text-white shadow-[var(--shadow-overlay)]"
                >
                  <div className="flex items-end gap-1">
                    <CountUpNumber
                      value={sample.overallScore}
                      delay={0.35}
                      duration={0.85}
                      className="font-mono-num text-[30px] leading-none font-bold"
                    />
                    <span className="font-mono-num pb-0.5 text-xs font-medium text-white/80">
                      / 100
                    </span>
                  </div>
                  <div className="font-mono-num mt-1 text-[11px] font-medium text-[var(--color-brand-tint)]">
                    {sample.heroBadgeSummary}
                  </div>
                </motion.div>

                <motion.div
                  initial={{ opacity: 0, x: -14 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.5, delay: 0.42, ease: EASE_OUT_EXPO }}
                  className="rounded-xl border border-[var(--color-penalty)] bg-[var(--color-penalty-soft)] px-3 py-1.5 shadow-[var(--shadow-card)]"
                >
                  <div className="font-mono-num text-[11px] font-bold text-[var(--color-penalty)]">
                    {sample.heroPenaltyPill}
                  </div>
                  <motion.div
                    initial={{ scaleX: 0 }}
                    animate={{ scaleX: 1 }}
                    transition={{ duration: 0.5, delay: 0.6, ease: EASE_OUT_EXPO }}
                    style={{ transformOrigin: 'left' }}
                    className="mt-1 h-0.5 w-full rounded-full bg-[var(--color-penalty)]"
                  />
                </motion.div>
              </div>

              {/* Mobile Hand & Fanned Resumes Cutout anchored to bottom edge */}
              <motion.div
                initial={{ opacity: 0, y: 44 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.75, delay: 0.2, ease: EASE_OUT_EXPO }}
                className="pointer-events-none absolute inset-x-0 bottom-0 flex h-full items-end justify-end sm:justify-center"
              >
                <motion.img
                  src="/images/hero-hand-mobile.png"
                  alt="Hand holding resumes"
                  animate={{ y: [6, 0, 6] }}
                  transition={{ duration: 5.5, delay: 0.95, repeat: Infinity, ease: 'easeInOut' }}
                  className="h-[94%] w-auto max-w-none translate-x-6 object-contain object-bottom sm:translate-x-0"
                />
              </motion.div>
            </div>
          </div>
        </motion.div>

        {/* Mobile Sample Card beneath Hero */}
        <motion.div
          initial={{ opacity: 0, y: 14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.36, ease: EASE_OUT_EXPO }}
        >
          <Link
            to={`/results?sample=${sample.id}`}
            className="flex items-center justify-between gap-4 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] px-5 py-4 text-[var(--color-ink)] shadow-[var(--shadow-card)] transition-transform active:scale-[0.99]"
          >
            <div className="min-w-0">
              <div className="truncate text-[13px] font-semibold text-[var(--color-ink)] sm:text-sm">
                {sample.heroCaption}
              </div>
              <div className="mt-0.5 truncate text-xs text-[var(--color-text-secondary)]">
                {sample.heroSummary}
              </div>
            </div>
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[var(--color-brand-soft)] text-[var(--color-brand)]">
              <ArrowUpRight className="h-4 w-4" strokeWidth={2.2} />
            </span>
          </Link>
        </motion.div>
      </div>
    </section>
  )
}
