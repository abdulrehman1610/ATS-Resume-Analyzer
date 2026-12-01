const TONES = {
  neutral:
    'bg-[var(--color-surface)] text-[var(--color-text-secondary)] border-[var(--color-border)]',
  brand:
    'bg-[var(--color-brand-soft)] text-[var(--color-brand)] border-[#BFDBFE]',
  penalty:
    'bg-[var(--color-penalty-soft)] text-[var(--color-penalty)] border-[#FECACA]',
  success:
    'bg-[var(--color-success-soft)] text-[var(--color-success)] border-[#BBF7D0]',
  dark:
    'bg-[var(--color-ink)] text-white border-transparent',
}

export default function TagPill({ children, tone = 'neutral', mono = false, className = '' }) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium ${TONES[tone] ?? TONES.neutral} ${mono ? 'font-mono-num font-semibold' : ''} ${className}`}
    >
      {children}
    </span>
  )
}
