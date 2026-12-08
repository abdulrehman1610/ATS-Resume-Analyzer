import { motion } from 'framer-motion'
import { ArrowUp, ArrowUpRight, FileCheck, ShieldCheck } from 'lucide-react'
import { Link } from 'react-router-dom'
import { EASE_OUT_EXPO } from '../motion/easing'
import PillButton from '../ui/PillButton'

const PRODUCT_LINKS = [
  { to: '/', label: 'Home' },
  { to: '/analyze', label: 'Analyze resume' },
  { to: '/rank', label: 'Rank resumes' },
  { to: '/results?sample=junior-ds', label: 'Sample report' },
]

const SYSTEM_LINKS = [
  { to: '/how-it-works', label: 'How scoring works' },
  { to: '/evaluation', label: 'Evaluation & fairness' },
  { to: '/how-it-works', label: '9 ATS format rules' },
  { to: '/results?sample=backend-py', label: 'Backend sample (81)' },
]

const RUBRIC_WEIGHTS = [
  { label: 'Skills', pts: 35 },
  { label: 'Semantic', pts: 25 },
  { label: 'Format', pts: 20 },
  { label: 'Exp', pts: 15 },
  { label: 'Edu', pts: 5 },
]

// Hard-edged angular white zigzag rays fanning cleanly from behind the centered 3D robot.
// Zero blur, zero glow — pure crisp vector strokes radiating into the mid-field so left & right
// text columns stay high-contrast and legible.
const PRIMARY_ZIGZAGS = [
  // Upper-left bold bolt
  { d: 'M 700 215 L 610 158 L 626 122 L 515 70 L 530 34 L 440 -4', width: 15, delay: 0.04 },
  // Mid-left bold bolt
  { d: 'M 700 245 L 585 225 L 568 262 L 458 242 L 440 278 L 368 266', width: 14, delay: 0.08 },
  // Lower-left bold bolt
  { d: 'M 700 290 L 615 335 L 588 312 L 495 378 L 468 356 L 395 424', width: 13, delay: 0.12 },
  // Upper-right bold bolt
  { d: 'M 700 215 L 790 158 L 774 122 L 885 70 L 870 34 L 960 -4', width: 15, delay: 0.04 },
  // Mid-right bold bolt
  { d: 'M 700 245 L 815 225 L 832 262 L 942 242 L 960 278 L 1032 266', width: 14, delay: 0.08 },
  // Lower-right bold bolt
  { d: 'M 700 290 L 785 335 L 812 312 L 905 378 L 932 356 L 1005 424', width: 13, delay: 0.12 },
]

const SECONDARY_ZIGZAGS = [
  // Crisp structural inner-top accents
  { d: 'M 700 185 L 642 104 L 664 82 L 605 -6', width: 9, delay: 0.14 },
  { d: 'M 700 185 L 758 104 L 736 82 L 795 -6', width: 9, delay: 0.14 },
  // Subtle lower-mid crisp echoes (pure solid tinted white, zero blur)
  { d: 'M 700 265 L 598 292 L 582 270 L 496 306', width: 8, delay: 0.16 },
  { d: 'M 700 265 L 802 292 L 818 270 L 904 306', width: 8, delay: 0.16 },
]

function ZigzagBackdrop({ className = '' }) {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 1400 420"
      preserveAspectRatio="xMidYMid slice"
      className={`pointer-events-none select-none ${className}`}
    >
      {/* Secondary crisp geometric rays (solid semi-opaque white, zero blur) */}
      <g fill="none" stroke="rgba(255, 255, 255, 0.28)" strokeLinejoin="miter" strokeLinecap="butt">
        {SECONDARY_ZIGZAGS.map((ray, idx) => (
          <motion.path
            key={`sec-${idx}`}
            d={ray.d}
            strokeWidth={ray.width}
            strokeMiterlimit="6"
            initial={{ pathLength: 0, opacity: 0 }}
            whileInView={{ pathLength: 1, opacity: 1 }}
            viewport={{ once: true, amount: 0.15 }}
            transition={{ duration: 0.65, delay: ray.delay, ease: EASE_OUT_EXPO }}
          />
        ))}
      </g>

      {/* Primary bold pure-white hard-edged zigzag rays */}
      <g fill="none" stroke="#FFFFFF" strokeLinejoin="miter" strokeLinecap="butt">
        {PRIMARY_ZIGZAGS.map((ray, idx) => (
          <motion.path
            key={`pri-${idx}`}
            d={ray.d}
            strokeWidth={ray.width}
            strokeMiterlimit="6"
            initial={{ pathLength: 0, opacity: 0 }}
            whileInView={{ pathLength: 1, opacity: 1 }}
            viewport={{ once: true, amount: 0.15 }}
            transition={{ duration: 0.72, delay: ray.delay, ease: EASE_OUT_EXPO }}
          />
        ))}
      </g>
    </svg>
  )
}

export default function Footer() {
  const scrollToTop = () => {
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  return (
    <footer
      aria-label="Site footer"
      className="w-full overflow-hidden rounded-[28px] bg-[var(--color-ink)] shadow-[var(--shadow-overlay)]"
    >
      {/* TIER 1: Primary Brand Blue Stage (#2563EB) with Centered Top-to-Bottom 3D Robot + Thick White Zigzags */}
      <div className="relative overflow-hidden bg-[var(--color-brand)] text-white">
        {/* Desktop full-stage crisp white zigzag burst centered behind the robot */}
        <ZigzagBackdrop className="absolute inset-0 hidden h-full w-full lg:block" />

        {/* Mobile / Tablet visual header stage (< 1024px): crisp zigzags + centered 3D robot */}
        <div className="relative h-[250px] w-full overflow-hidden border-b border-white/20 sm:h-[290px] lg:hidden">
          <ZigzagBackdrop className="absolute inset-0 h-full w-full" />
          <motion.div
            initial={{ opacity: 0, y: 28 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.2 }}
            transition={{ duration: 0.75, ease: EASE_OUT_EXPO }}
            className="pointer-events-none relative z-10 flex h-full w-full items-end justify-center pt-3"
          >
            <img
              src="/images/footer-robot-cutout.png"
              alt="3D ATS robot holding fanned resumes"
              className="h-full w-auto max-w-none object-contain object-bottom drop-shadow-[0_12px_20px_rgba(11,11,15,0.28)]"
            />
          </motion.div>
        </div>

        {/* Main 3-zone grid on desktop (Left copy/CTA | Center top-to-bottom 3D Robot | Right links + Dark Rubric Card) */}
        <div className="relative z-10 grid grid-cols-1 lg:min-h-[390px] lg:grid-cols-[1fr_minmax(280px,360px)_1fr] xl:min-h-[420px] xl:grid-cols-[1fr_minmax(320px,420px)_1fr]">
          {/* LEFT ZONE: Editorial headline, value prop & CTAs */}
          <div className="flex flex-col justify-between gap-6 p-6 sm:p-8 lg:py-10 lg:pr-4 lg:pl-10 xl:py-12 xl:pl-12">
            <div className="flex flex-col items-start gap-4">
              <span className="font-mono-num inline-flex items-center gap-2 rounded-full border border-white/30 bg-white/15 px-3 py-1 text-[11px] font-semibold tracking-[0.08em] text-white">
                <span className="h-1.5 w-1.5 rounded-full bg-white" />
                EXPLAINABLE ATS ENGINE
              </span>

              <h2 className="font-display text-[40px] leading-[0.96] tracking-[0.015em] text-white sm:text-[46px] xl:text-[54px]">
                PASS THE PARSER.
                <span className="block text-[var(--color-brand-tint)]">REACH THE HUMAN.</span>
              </h2>

              <p className="max-w-[380px] text-sm leading-relaxed text-white/90 sm:text-[15px]">
                Inspect every skill match, semantic score, and layout penalty before your resume
                ever hits a recruiter&apos;s screening queue.
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-3">
              <PillButton
                to="/analyze"
                variant="secondary"
                size="md"
                className="h-[44px] px-6 shadow-[var(--shadow-card)]"
              >
                <span>Analyze resume</span>
                <ArrowUpRight className="h-4 w-4" strokeWidth={2.3} />
              </PillButton>
              <Link
                to="/rank"
                className="inline-flex h-[44px] items-center justify-center rounded-full border border-white/35 bg-white/10 px-5 text-sm font-semibold text-white transition-all duration-200 hover:-translate-y-0.5 hover:bg-white/20 active:scale-[0.97]"
              >
                Rank a batch
              </Link>
            </div>
          </div>

          {/* CENTER ZONE (Desktop): 3D Robot holding fanned resumes fitted cleanly top-to-bottom */}
          <div className="pointer-events-none relative hidden items-end justify-center self-stretch overflow-hidden pt-3 lg:flex">
            <motion.div
              initial={{ opacity: 0, y: 40 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, amount: 0.2 }}
              transition={{ duration: 0.8, ease: EASE_OUT_EXPO }}
              className="flex h-full w-full items-end justify-center"
            >
              <motion.img
                src="/images/footer-robot-cutout.png"
                alt="3D ATS robot holding fanned resumes"
                animate={{ y: [4, -2, 4] }}
                transition={{ duration: 5.4, repeat: Infinity, ease: 'easeInOut' }}
                className="h-[378px] w-auto max-w-none object-contain object-bottom drop-shadow-[0_14px_24px_rgba(11,11,15,0.28)] xl:h-[408px]"
              />
            </motion.div>
          </div>

          {/* RIGHT ZONE: Structured footer navigation columns + Dark-Ink Rubric Card */}
          <div className="flex flex-col justify-between gap-7 border-t border-white/15 p-6 sm:p-8 lg:border-t-0 lg:py-10 lg:pr-10 lg:pl-4 xl:py-12 xl:pr-12">
            <nav aria-label="Footer navigation" className="grid grid-cols-2 gap-6 sm:gap-8">
              <div className="flex flex-col gap-3">
                <h3 className="font-mono-num text-[11px] font-bold tracking-[0.1em] text-[var(--color-brand-tint)] uppercase">
                  Product
                </h3>
                <ul className="flex flex-col gap-2.5">
                  {PRODUCT_LINKS.map((item) => (
                    <li key={item.label}>
                      <Link
                        to={item.to}
                        className="group inline-flex items-center gap-1.5 text-sm font-medium text-white/90 transition-colors hover:text-white"
                      >
                        <span>{item.label}</span>
                        <ArrowUpRight className="h-3.5 w-3.5 opacity-0 transition-all duration-150 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 group-hover:opacity-100" />
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>

              <div className="flex flex-col gap-3">
                <h3 className="font-mono-num text-[11px] font-bold tracking-[0.1em] text-[var(--color-brand-tint)] uppercase">
                  System
                </h3>
                <ul className="flex flex-col gap-2.5">
                  {SYSTEM_LINKS.map((item) => (
                    <li key={item.label}>
                      <Link
                        to={item.to}
                        className="group inline-flex items-center gap-1.5 text-sm font-medium text-white/90 transition-colors hover:text-white"
                      >
                        <span>{item.label}</span>
                        <ArrowUpRight className="h-3.5 w-3.5 opacity-0 transition-all duration-150 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 group-hover:opacity-100" />
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            </nav>

            {/* Dark-Ink Rubric Breakdown Card (echoes the hero's floating dark score card) */}
            <div className="rounded-[20px] border border-white/20 bg-[var(--color-ink)] p-4 text-white shadow-[var(--shadow-card)]">
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono-num text-[10px] font-semibold tracking-[0.08em] text-white/70 uppercase">
                  100-pt rubric weights
                </span>
                <span className="font-mono-num inline-flex items-center gap-1.5 text-[10px] font-semibold text-[#4ADE80]">
                  <span className="h-1.5 w-1.5 rounded-full bg-[#4ADE80]" />
                  DETERMINISTIC
                </span>
              </div>
              <div className="mt-3 grid grid-cols-5 gap-1.5">
                {RUBRIC_WEIGHTS.map((item) => (
                  <div
                    key={item.label}
                    className="flex flex-col items-center rounded-xl border border-white/10 bg-white/[0.06] px-1.5 py-2 text-center"
                  >
                    <span className="font-mono-num text-sm font-bold text-white">{item.pts}</span>
                    <span className="mt-0.5 truncate text-[9px] font-medium text-white/70 sm:text-[10px]">
                      {item.label}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* TIER 2: Docked Dark-Ink (#0B0B0F) Utility Foundation Bar */}
      <div className="border-t border-white/10 bg-[var(--color-ink)] px-6 py-4 text-white sm:px-8 lg:px-10 xl:px-12">
        <div className="flex flex-col items-start justify-between gap-3.5 lg:flex-row lg:items-center">
          {/* Brand Lockup */}
          <Link
            to="/"
            className="group flex items-center gap-2.5 text-sm font-bold tracking-[-0.01em] text-white"
          >
            <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-[var(--color-brand)] text-white transition-transform duration-200 group-hover:scale-105">
              <FileCheck className="h-4 w-4" strokeWidth={2.2} />
            </span>
            <span>ATS Resume Analyzer</span>
            <span className="font-mono-num hidden text-xs font-normal text-white/45 sm:inline">
              · Explainable NLP Scoring
            </span>
          </Link>

          {/* Privacy Guarantee Pill */}
          <div className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/[0.06] px-3.5 py-1.5 text-xs font-medium text-white/90">
            <ShieldCheck className="h-3.5 w-3.5 shrink-0 text-[#4ADE80]" />
            <span>Files processed in memory · never stored</span>
          </div>

          {/* Copyright + Back to Top */}
          <div className="flex w-full items-center justify-between gap-4 border-t border-white/10 pt-3 lg:w-auto lg:justify-end lg:border-t-0 lg:pt-0">
            <span className="font-mono-num text-[11px] text-white/50 sm:text-xs">
              © 2026 ATS Resume Analyzer
            </span>
            <button
              type="button"
              onClick={scrollToTop}
              className="inline-flex shrink-0 cursor-pointer items-center gap-1.5 rounded-full border border-white/20 bg-white/[0.08] px-3.5 py-1.5 text-xs font-semibold whitespace-nowrap text-white transition-colors hover:bg-white/15"
            >
              <span>Back to top</span>
              <ArrowUp className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      </div>
    </footer>
  )
}
