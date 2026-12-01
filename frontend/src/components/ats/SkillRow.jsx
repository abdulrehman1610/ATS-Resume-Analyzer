const STATUS_META = {
  matched: {
    dot: 'bg-[var(--color-success)]',
    label: 'Matched',
    text: 'text-[var(--color-success)]',
  },
  partial: {
    dot: 'bg-[var(--color-brand)]',
    label: 'Semantic match',
    text: 'text-[var(--color-brand)]',
  },
  missing_required: {
    dot: 'bg-[var(--color-penalty)]',
    label: 'Missing required',
    text: 'text-[var(--color-penalty)]',
  },
  missing_preferred: {
    dot: 'bg-[var(--color-text-muted)]',
    label: 'Missing preferred',
    text: 'text-[var(--color-text-muted)]',
  },
}

export default function SkillRow({ skill, status = 'matched', detail }) {
  const meta = STATUS_META[status] ?? STATUS_META.matched

  return (
    <div className="flex items-center justify-between gap-3 border-b border-[var(--color-border)] py-2.5 last:border-b-0">
      <div className="flex min-w-0 items-center gap-2.5">
        <span
          className={`h-2.5 w-2.5 shrink-0 rounded-full ${meta.dot}`}
          aria-hidden="true"
        />
        <div className="min-w-0">
          <span className="text-sm font-medium text-[var(--color-ink)]">{skill}</span>
          {detail && (
            <span className="ml-2 text-xs text-[var(--color-text-muted)]">{detail}</span>
          )}
        </div>
      </div>
      <span className={`shrink-0 text-xs font-semibold ${meta.text}`}>{meta.label}</span>
    </div>
  )
}
