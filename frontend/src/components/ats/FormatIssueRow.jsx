const SEVERITY_STYLES = {
  critical: 'bg-[var(--color-penalty)] text-white border-transparent',
  high: 'bg-[var(--color-penalty-soft)] text-[var(--color-penalty)] border-[#FECACA]',
  medium: 'bg-[#FFFBEB] text-[#B45309] border-[#FDE68A]',
  low: 'bg-[var(--color-bg)] text-[var(--color-text-secondary)] border-[var(--color-border)]',
}

export default function FormatIssueRow({ rule, severity = 'medium', penalty, detail }) {
  const sevKey = String(severity).toLowerCase()
  const sevLabel = sevKey.charAt(0).toUpperCase() + sevKey.slice(1)
  const penaltyText = penalty > 0 ? `-${penalty}` : `${penalty}`

  return (
    <div className="flex items-start justify-between gap-4 rounded-xl border border-[var(--color-border)] bg-[var(--color-surface)] px-4 py-3">
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-sm font-semibold text-[var(--color-ink)]">{rule}</span>
          <span
            className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${SEVERITY_STYLES[sevKey] ?? SEVERITY_STYLES.medium}`}
          >
            {sevLabel}
          </span>
        </div>
        {detail && (
          <p className="mt-1 text-xs leading-relaxed text-[var(--color-text-secondary)]">
            {detail}
          </p>
        )}
      </div>
      <span className="font-mono-num shrink-0 rounded-lg border border-[#FECACA] bg-[var(--color-penalty-soft)] px-2.5 py-1 text-xs font-bold text-[var(--color-penalty)]">
        {penaltyText} pts
      </span>
    </div>
  )
}
