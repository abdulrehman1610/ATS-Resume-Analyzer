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
    <footer className="w-full rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] px-6 py-5 sm:px-8">
      <div className="flex flex-col items-start justify-between gap-5 lg:flex-row lg:items-center">
        <Link
          to="/"
          className="flex items-center gap-2.5 text-sm font-bold tracking-[-0.01em] text-[var(--color-ink)]"
        >
          <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-[var(--color-brand)] text-white">
            <FileCheck className="h-4 w-4" strokeWidth={2.2} />
          </span>
          <span>ATS Resume Analyzer</span>
        </Link>

        <nav aria-label="Footer navigation" className="flex flex-wrap items-center gap-x-6 gap-y-2">
          {FOOTER_LINKS.map((item) => (
            <Link
              key={item.to}
              to={item.to}
              className="text-sm text-[var(--color-text-secondary)] transition-colors hover:text-[var(--color-ink)]"
            >
              {item.label}
            </Link>
          ))}
        </nav>

        <div className="inline-flex items-center gap-2 rounded-full border border-[var(--color-border)] bg-[var(--color-success-soft)] px-3.5 py-1.5 text-xs font-medium text-[var(--color-ink)]">
          <ShieldCheck className="h-3.5 w-3.5 shrink-0 text-[var(--color-success)]" />
          <span>Files are processed in memory and deleted after analysis</span>
        </div>
      </div>
    </footer>
  )
}
