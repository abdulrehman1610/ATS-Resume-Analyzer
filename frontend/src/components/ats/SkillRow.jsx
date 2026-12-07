const STATUS_META = {
  matched: {
    dot: 'bg-[var(--color-success)]',
    chip: 'border-[#BBF7D0] bg-[var(--color-success-soft)] text-[var(--color-ink)]',
  },
  partial: {
    dot: 'bg-[var(--color-brand)]',
    chip: 'border-[var(--color-brand-tint)] bg-[var(--color-brand-soft)] text-[var(--color-ink)]',
  },
  missing_required: {
    dot: 'bg-[var(--color-penalty)]',
    chip: 'border-[#FECACA] bg-[var(--color-penalty-soft)] text-[var(--color-ink)]',
  },
  missing_preferred: {
    dot: 'bg-[var(--color-text-muted)]',
    chip: 'border-[var(--color-border)] bg-[var(--color-bg)] text-[var(--color-text-secondary)]',
  },
}

export default function SkillRow({ skill, status = 'matched', detail }) {
  const meta = STATUS_META[status] ?? STATUS_META.matched

  return (
    <li
      className={`inline-flex max-w-full items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-medium ${meta.chip}`}
      title={detail || skill}
    >
      <span className={`h-1.5 w-1.5 shrink-0 rounded-full ${meta.dot}`} aria-hidden="true" />
      <span className="truncate">{skill}</span>
      {detail && (
        <span className="font-mono-num shrink-0 text-[10px] text-[var(--color-text-muted)]">
          {detail}
        </span>
      )}
    </li>
  )
}
