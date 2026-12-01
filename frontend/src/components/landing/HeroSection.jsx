import { ArrowUpRight, FileCheck, Menu, X } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { SAMPLE_ANALYSES } from '../../data/samples'
import PillButton from '../ui/PillButton'

const HERO_NOTCH_PATH =
  'M0 28q0-5.57 2.131-10.715 2.132-5.146 6.07-9.084 3.938-3.938 9.084-6.07 5.145-2.131 10.715-2.131h496q5.172 0 9.95 1.979 4.778 1.979 8.435 5.636 3.657 3.657 5.636 8.435 1.979 4.778 1.979 9.95 0 5.172 1.979 9.95 1.979 4.778 5.636 8.435 3.657 3.657 8.435 5.636 4.778 1.979 9.95 1.979h240q5.172 0 9.95-1.979 4.778-1.979 8.435-5.636 3.657-3.657 5.636-8.435 1.979-4.778 1.979-9.95 0-5.172 1.979-9.95 1.979-4.778 5.636-8.435 3.657-3.657 8.435-5.636 4.778-1.979 9.95-1.979h496q5.569 0 10.715 2.131 5.146 2.132 9.084 6.07 3.938 3.938 6.07 9.084 2.131 5.145 2.131 10.715v764q0 5.569-2.131 10.715-2.132 5.146-6.07 9.084-3.938 3.938-9.084 6.07-5.146 2.131-10.715 2.131h-1336q-5.57 0-10.715-2.131-5.146-2.132-9.084-6.07-3.938-3.938-6.07-9.084-2.131-5.146-2.131-10.715v-764z'

export default function HeroSection() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const sample = SAMPLE_ANALYSES[0]

  return (
    <section aria-label="Hero" className="w-full">
      {/* Desktop notched hero (1024px+) */}
      <div className="relative hidden aspect-[1392/820] w-full select-none lg:block">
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

          {/* Layer 1: Notched blue frame + sky & clouds background */}
          <path d={HERO_NOTCH_PATH} fill="#2563EB" />
          <g clipPath="url(#hero-notch-clip)">
            <image
              href="/images/hero-bg.jpg"
              width="1024"
              height="571"
              preserveAspectRatio="none"
              transform="matrix(1.436077 0 0 1.436077 -39.2715 0)"
            />

            {/* Layer 2: Solid white display headline behind hand & resumes */}
            <text
              x="696"
              y="292"
              textAnchor="middle"
              fill="#FFFFFF"
              fontFamily="'Anton', Impact, 'Arial Narrow', sans-serif"
              fontSize="182"
              letterSpacing="1.5"
            >
              KNOW YOUR SCORE
            </text>

            {/* Layer 3: Foreground cutout of hand holding fanned resumes */}
            <image
              href="/images/hero-hand-cutout.png"
              width="1024"
              height="571"
              preserveAspectRatio="none"
              transform="matrix(1.436077 0 0 1.436077 -39.2715 0)"
            />

            {/* Layer 4: Outline-only stroke above the hand/resumes */}
            <text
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
            >
              KNOW YOUR SCORE
            </text>
          </g>
        </svg>

        {/* Top center brand inside the white cutout notch */}
        <Link
          to="/"
          className="absolute top-[1.5%] left-1/2 z-10 flex -translate-x-1/2 items-center gap-2 text-sm font-bold tracking-[-0.01em] text-[var(--color-ink)]"
        >
          <span className="flex h-6 w-6 items-center justify-center rounded-[6px] bg-[var(--color-brand)] text-white">
            <FileCheck className="h-3.5 w-3.5" strokeWidth={2.3} />
          </span>
          <span className="whitespace-nowrap">ATS Resume Analyzer</span>
        </Link>

        {/* Floating left nav */}
        <nav
          aria-label="Hero left navigation"
          className="absolute top-[2%] left-[2.3%] z-10 flex items-center gap-6"
        >
          <Link
            to="/"
            className="rounded-full border border-[var(--color-glass-border)] bg-[var(--color-glass-bg)] px-4 py-2 text-sm font-semibold text-white backdrop-blur-sm"
          >
            Home
          </Link>
          <Link
            to="/how-it-works"
            className="text-sm font-medium text-white/85 transition-colors hover:text-white"
          >
            How scoring works
          </Link>
        </nav>

        {/* Floating right nav */}
        <div className="absolute top-[1.8%] right-[2.3%] z-10 flex items-center gap-6">
          <Link
            to="/evaluation"
            className="text-sm font-medium text-white/85 transition-colors hover:text-white"
          >
            Evaluation
          </Link>
          <PillButton to="/analyze" variant="secondary" size="sm" className="h-[38px] px-5">
            Analyze resume
          </PillButton>
        </div>

        {/* Left supporting copy + white pill CTA */}
        <div className="absolute top-[48%] left-[3.6%] z-10 flex max-w-[310px] flex-col items-start gap-5">
          <p className="text-[17px] leading-[1.5] font-semibold text-white drop-shadow-[0_2px_6px_rgba(11,11,15,0.45)]">
            Score your resume against any job description across five weighted criteria — every
            point explained, never guessed.
          </p>
          <PillButton to="/analyze" variant="secondary" size="md" className="h-[44px] px-6 shadow-[var(--shadow-card)]">
            Analyze resume
          </PillButton>
        </div>

        {/* Right floating score badge + format penalty pill */}
        <div className="absolute top-[47%] right-[3.6%] z-10 flex flex-col items-start gap-3">
          <div className="rounded-[20px] border-2 border-white bg-[var(--color-ink)] px-4 py-3 text-white shadow-[var(--shadow-overlay)]">
            <div className="flex items-end gap-1.5">
              <span className="font-mono-num text-[32px] leading-none font-bold">
                {sample.overallScore}
              </span>
              <span className="font-mono-num pb-0.5 text-sm font-medium text-white/80">/ 100</span>
            </div>
            <div className="font-mono-num mt-1.5 text-xs font-medium text-[var(--color-brand-tint)]">
              {sample.heroBadgeSummary}
            </div>
          </div>

          <div className="rounded-xl border border-[var(--color-penalty)] bg-[var(--color-penalty-soft)] px-4 py-2 shadow-[var(--shadow-card)]">
            <div className="font-mono-num text-xs font-bold text-[var(--color-penalty)]">
              {sample.heroPenaltyPill}
            </div>
            <div className="mt-1.5 h-0.5 w-full rounded-full bg-[var(--color-penalty)]" />
          </div>
        </div>

        {/* Bottom-right sample caption card */}
        <Link
          to={`/results?sample=${sample.id}`}
          className="group absolute right-[3.2%] bottom-[4.2%] z-10 flex w-[356px] items-center justify-between gap-4 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] px-5 py-4 shadow-[var(--shadow-overlay)] transition-transform hover:-translate-y-0.5"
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
            <ArrowUpRight className="h-4 w-4" strokeWidth={2.2} />
          </span>
        </Link>
      </div>

      {/* Responsive Mobile & Tablet Hero (390px – 1023px) */}
      <div className="relative overflow-hidden rounded-[28px] bg-[var(--color-brand)] text-white lg:hidden">
        <img
          src="/images/hero-bg.jpg"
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
              className="flex h-8 w-8 items-center justify-center rounded-full border border-[var(--color-border)]"
            >
              {mobileMenuOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
            </button>
          </div>

          {mobileMenuOpen && (
            <div className="flex flex-col gap-1 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-3 text-[var(--color-ink)] shadow-[var(--shadow-card)]">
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
            </div>
          )}

          {/* Knockout visual stage */}
          <div className="relative mx-auto aspect-[16/10] w-full max-w-[540px] overflow-hidden rounded-[20px]">
            <svg viewBox="0 0 1024 571" className="h-full w-full" aria-label="Know your score">
              <text
                x="512"
                y="210"
                textAnchor="middle"
                fill="#FFFFFF"
                fontFamily="'Anton', Impact, 'Arial Narrow', sans-serif"
                fontSize="126"
                letterSpacing="1.5"
              >
                KNOW YOUR SCORE
              </text>
              <image href="/images/hero-hand-cutout.png" width="1024" height="571" />
              <text
                x="512"
                y="210"
                textAnchor="middle"
                fill="none"
                stroke="#FFFFFF"
                strokeWidth="2.2"
                fontFamily="'Anton', Impact, 'Arial Narrow', sans-serif"
                fontSize="126"
                letterSpacing="1.5"
              >
                KNOW YOUR SCORE
              </text>
            </svg>
          </div>

          <div className="flex flex-col gap-4">
            <p className="text-base leading-relaxed font-semibold text-white drop-shadow-[0_2px_6px_rgba(11,11,15,0.45)]">
              Score your resume against any job description across five weighted criteria — every
              point explained, never guessed.
            </p>

            <div className="flex flex-wrap items-center gap-3">
              <PillButton to="/analyze" variant="secondary" size="md">
                Analyze resume
              </PillButton>
              <div className="inline-flex items-center gap-2 rounded-full bg-[var(--color-ink)] px-3.5 py-2 font-mono-num text-xs font-bold text-white">
                <span>{sample.overallScore} / 100</span>
                <span className="text-[var(--color-brand-tint)]">{sample.heroBadgeSummary}</span>
              </div>
            </div>

            <Link
              to={`/results?sample=${sample.id}`}
              className="flex items-center justify-between gap-3 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] px-4 py-3 text-[var(--color-ink)] shadow-[var(--shadow-card)]"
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
          </div>
        </div>
      </div>
    </section>
  )
}
