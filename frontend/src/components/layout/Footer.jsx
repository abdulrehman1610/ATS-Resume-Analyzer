import { motion } from 'framer-motion'
import { ArrowUpRight } from 'lucide-react'
import { Link } from 'react-router-dom'
import { EASE_OUT_EXPO } from '../motion/easing'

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

// Hard-edged angular white zigzag rays fanning cleanly from behind the centered 3D robot.
// Zero blur, zero glow — positioned in the central visual field so left copy and right links stay crisp.
const PRIMARY_ZIGZAGS = [
  // Upper-left bold bolt
  { d: 'M 700 198 L 612 142 L 628 106 L 522 56 L 536 22 L 456 -8', width: 15, delay: 0.04 },
  // Mid-left bold bolt (kept cleanly clear of vertically centered left text)
  { d: 'M 700 232 L 606 216 L 590 250 L 516 236 L 502 266 L 468 258', width: 14, delay: 0.08 },
  // Lower-left bold bolt
  { d: 'M 700 278 L 615 322 L 590 300 L 508 362 L 484 342 L 424 408', width: 13, delay: 0.12 },
  // Upper-right bold bolt
  { d: 'M 700 198 L 788 142 L 772 106 L 878 56 L 864 22 L 944 -8', width: 15, delay: 0.04 },
  // Mid-right bold bolt (kept cleanly clear of vertically centered right links)
  { d: 'M 700 232 L 794 216 L 810 250 L 884 236 L 898 266 L 932 258', width: 14, delay: 0.08 },
  // Lower-right bold bolt
  { d: 'M 700 278 L 785 322 L 810 300 L 892 362 L 916 342 L 976 408', width: 13, delay: 0.12 },
]

const SECONDARY_ZIGZAGS = [
  { d: 'M 700 172 L 642 94 L 664 74 L 606 -8', width: 9, delay: 0.14 },
  { d: 'M 700 172 L 758 94 L 736 74 L 794 -8', width: 9, delay: 0.14 },
  { d: 'M 700 256 L 606 282 L 590 262 L 516 296', width: 8, delay: 0.16 },
  { d: 'M 700 256 L 794 282 L 810 262 L 884 296', width: 8, delay: 0.16 },
]

function ZigzagBackdrop({ className = '' }) {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 1400 390"
      preserveAspectRatio="xMidYMid slice"
      className={`pointer-events-none select-none ${className}`}
    >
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
  return (
    <footer
      aria-label="Site footer"
      className="relative w-full overflow-hidden rounded-[28px] bg-[var(--color-brand)] text-white shadow-[var(--shadow-overlay)]"
    >
      {/* Desktop full-stage crisp white zigzag burst centered behind the robot */}
      <ZigzagBackdrop className="absolute inset-0 hidden h-full w-full lg:block" />

      {/* Mobile / Tablet visual header stage (< 1024px) */}
      <div className="relative h-[240px] w-full overflow-hidden border-b border-white/20 sm:h-[280px] lg:hidden">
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

      {/* Main 3-column desktop stage: Vertically centered Left copy | Top-to-bottom 3D Robot | Vertically centered Right links */}
      <div className="relative z-10 grid grid-cols-1 lg:min-h-[360px] lg:grid-cols-[1fr_minmax(280px,360px)_1fr] xl:min-h-[390px] xl:grid-cols-[1fr_minmax(320px,420px)_1fr]">
        {/* LEFT ZONE: Vertically centered headline + copy */}
        <div className="flex flex-col items-start justify-center gap-4 p-6 sm:p-8 lg:py-10 lg:pr-4 lg:pl-10 xl:py-12 xl:pl-14">
          <h2 className="font-display text-[40px] leading-[0.96] tracking-[0.015em] text-white sm:text-[46px] xl:text-[56px]">
            PASS THE PARSER.
            <span className="block text-[var(--color-brand-tint)]">REACH THE HUMAN.</span>
          </h2>

          <p className="max-w-[380px] text-sm leading-relaxed text-white/90 sm:text-[15px]">
            Inspect every skill match, semantic score, and layout penalty before your resume ever
            hits a recruiter&apos;s screening queue.
          </p>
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
              className="h-[348px] w-auto max-w-none object-contain object-bottom drop-shadow-[0_14px_24px_rgba(11,11,15,0.28)] xl:h-[378px]"
            />
          </motion.div>
        </div>

        {/* RIGHT ZONE: Vertically centered 2-column footer navigation */}
        <div className="flex flex-col justify-center border-t border-white/15 p-6 sm:p-8 lg:items-end lg:border-t-0 lg:py-10 lg:pr-10 lg:pl-12 xl:py-12 xl:pr-14 xl:pl-16">
          <nav
            aria-label="Footer navigation"
            className="grid w-full grid-cols-2 gap-6 sm:gap-10 lg:w-auto lg:gap-12 xl:gap-16"
          >
            <div className="flex flex-col gap-3.5">
              <h3 className="font-mono-num text-[11px] font-bold tracking-[0.1em] text-[var(--color-brand-tint)] uppercase">
                Product
              </h3>
              <ul className="flex flex-col gap-3">
                {PRODUCT_LINKS.map((item) => (
                  <li key={item.label}>
                    <Link
                      to={item.to}
                      className="group inline-flex items-center gap-1.5 text-sm font-medium text-white/90 transition-colors hover:text-white xl:text-[15px]"
                    >
                      <span>{item.label}</span>
                      <ArrowUpRight className="h-3.5 w-3.5 opacity-0 transition-all duration-150 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 group-hover:opacity-100" />
                    </Link>
                  </li>
                ))}
              </ul>
            </div>

            <div className="flex flex-col gap-3.5">
              <h3 className="font-mono-num text-[11px] font-bold tracking-[0.1em] text-[var(--color-brand-tint)] uppercase">
                System
              </h3>
              <ul className="flex flex-col gap-3">
                {SYSTEM_LINKS.map((item) => (
                  <li key={item.label}>
                    <Link
                      to={item.to}
                      className="group inline-flex items-center gap-1.5 text-sm font-medium text-white/90 transition-colors hover:text-white xl:text-[15px]"
                    >
                      <span>{item.label}</span>
                      <ArrowUpRight className="h-3.5 w-3.5 opacity-0 transition-all duration-150 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 group-hover:opacity-100" />
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          </nav>
        </div>
      </div>
    </footer>
  )
}
