export default function FixRow({ points, title, description, category }) {
  return (
    <div className="flex items-start gap-3.5 rounded-xl border border-[var(--color-border)] bg-[var(--color-surface)] px-4 py-3">
      <span className="font-mono-num mt-0.5 inline-flex h-8 min-w-[46px] shrink-0 items-center justify-center rounded-lg border border-[#BBF7D0] bg-[var(--color-success-soft)] px-2 text-sm font-bold text-[var(--color-success)]">
        +{points}
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <h4 className="text-sm font-semibold text-[var(--color-ink)]">{title}</h4>
          {category && (
            <span className="rounded-full bg-[var(--color-bg)] px-2 py-0.5 text-[11px] font-medium text-[var(--color-text-muted)]">
              {category}
            </span>
          )}
        </div>
        <p className="mt-0.5 text-xs leading-relaxed text-[var(--color-text-secondary)]">
          {description}
        </p>
      </div>
    </div>
  )
}
