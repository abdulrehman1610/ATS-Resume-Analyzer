import { ArrowUpRight } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function OverlayCard({
  title,
  subtitle,
  tone = 'light',
  to,
  onClick,
  className = '',
}) {
  const isDark = tone === 'dark'
  const cardClasses = isDark
    ? 'bg-[var(--color-overlay-dark)] border-[var(--color-glass-border)] text-white'
    : 'bg-[var(--color-surface)] border-[var(--color-border)] text-[var(--color-ink)]'

  const subtitleClasses = isDark
    ? 'text-[var(--color-brand-tint)]'
    : 'text-[var(--color-text-secondary)]'

  const circleClasses = isDark
    ? 'bg-[var(--color-brand)] text-white group-hover:bg-[var(--color-brand-hover)]'
    : 'bg-[var(--color-brand-soft)] text-[var(--color-brand)] group-hover:bg-[var(--color-brand-tint)]'

  const content = (
    <div
      className={`group flex items-center justify-between gap-4 rounded-[20px] border px-4 py-3.5 shadow-[var(--shadow-overlay)] backdrop-blur-sm transition-all duration-200 hover:-translate-y-1 active:translate-y-0 ${cardClasses} ${className}`}
    >
      <div className="min-w-0">
        <div className="truncate text-sm font-semibold tracking-[-0.01em]">{title}</div>
        {subtitle && (
          <div className={`mt-0.5 truncate text-xs ${subtitleClasses}`}>{subtitle}</div>
        )}
      </div>
      <span
        className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full transition-colors ${circleClasses}`}
        aria-hidden="true"
      >
        <ArrowUpRight
          className="h-4 w-4 transition-transform duration-200 group-hover:translate-x-0.5 group-hover:-translate-y-0.5"
          strokeWidth={2.2}
        />
      </span>
    </div>
  )

  if (to) {
    return (
      <Link to={to} className="block focus-visible:outline-none">
        {content}
      </Link>
    )
  }

  if (onClick) {
    return (
      <button type="button" onClick={onClick} className="block w-full cursor-pointer text-left">
        {content}
      </button>
    )
  }

  return content
}
