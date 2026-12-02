import { FileCheck, ShieldCheck } from 'lucide-react'
import { Link } from 'react-router-dom'

const FOOTER_LINKS = [
  { to: '/', label: 'Home' },
  { to: '/how-it-works', label: 'How scoring works' },
  { to: '/evaluation', label: 'Evaluation' },
  { to: '/analyze', label: 'Analyze' },
  { to: '/rank', label: 'Rank resumes' },
]

export default function Footer() {
  return (
    <footer className="w-full rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-5 sm:px-8 sm:py-5">
      <div className="flex flex-col items-start justify-between gap-4 lg:flex-row lg:items-center lg:gap-5">
        <Link
          to="/"
          className="flex items-center gap-2.5 text-sm font-bold tracking-[-0.01em] text-[var(--color-ink)]"
        >
          <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-[var(--color-brand)] text-white">
            <FileCheck className="h-4 w-4" strokeWidth={2.2} />
          </span>
          <span>ATS Resume Analyzer</span>
        </Link>

        <nav
          aria-label="Footer navigation"
          className="flex flex-wrap items-center gap-x-5 gap-y-2.5 lg:gap-x-6"
        >
          {FOOTER_LINKS.map((item) => (
            <Link
              key={item.to}
              to={item.to}
              className="text-[13px] text-[var(--color-text-secondary)] transition-colors hover:text-[var(--color-ink)] sm:text-sm"
            >
              {item.label}
            </Link>
          ))}
        </nav>

        <div className="w-full border-t border-[var(--color-border)] pt-3.5 lg:w-auto lg:border-t-0 lg:pt-0">
          <div className="flex w-full items-center gap-2.5 rounded-xl border border-[var(--color-border)] bg-[var(--color-success-soft)] px-3.5 py-2.5 text-[11px] font-medium text-[var(--color-ink)] sm:text-xs lg:inline-flex lg:w-auto lg:rounded-full lg:py-1.5">
            <ShieldCheck className="h-4 w-4 shrink-0 text-[var(--color-success)] lg:h-3.5 lg:w-3.5" />
            <span>Files are processed in memory and deleted after analysis</span>
          </div>
        </div>
      </div>
    </footer>
  )
}
