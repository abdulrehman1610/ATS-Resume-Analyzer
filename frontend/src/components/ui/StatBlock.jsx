export default function StatBlock({ value, title, caption }) {
  return (
    <div className="flex flex-col gap-1.5">
      <div className="font-mono-num text-2xl font-bold tracking-[-0.02em] text-[var(--color-ink)]">
        {value}
      </div>
      <div className="text-sm font-semibold text-[var(--color-ink)]">{title}</div>
      {caption && (
        <p className="text-xs leading-relaxed text-[var(--color-text-secondary)]">{caption}</p>
      )}
    </div>
  )
}
