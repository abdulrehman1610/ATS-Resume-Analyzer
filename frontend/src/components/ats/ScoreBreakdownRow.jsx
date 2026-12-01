import { motion } from 'framer-motion'
import { EASE_OUT_EXPO } from '../motion/MotionPrimitives'

export default function ScoreBreakdownRow({
  label,
  score,
  max,
  note,
  tone = 'brand',
}) {
  const pct = max > 0 ? Math.max(0, Math.min(100, Math.round((score / max) * 100))) : 0

  const barColor =
    tone === 'penalty'
      ? 'bg-[var(--color-penalty)]'
      : tone === 'success'
        ? 'bg-[var(--color-success)]'
        : 'bg-[var(--color-brand)]'

  return (
    <div className="flex flex-col gap-1.5">
      <div className="flex items-baseline justify-between gap-3">
        <div className="flex flex-wrap items-baseline gap-2">
          <span className="text-sm font-medium text-[var(--color-ink)]">{label}</span>
          {note && (
            <span className="text-xs text-[var(--color-text-muted)]">{note}</span>
          )}
        </div>
        <span className="font-mono-num shrink-0 text-sm font-bold text-[var(--color-ink)]">
          {score} / {max}
        </span>
      </div>
      <div
        className="h-1.5 w-full overflow-hidden rounded-full bg-[var(--color-border)]"
        role="progressbar"
        aria-valuenow={score}
        aria-valuemin={0}
        aria-valuemax={max}
        aria-label={`${label} score`}
      >
        <motion.div
          initial={{ width: 0 }}
          whileInView={{ width: `${pct}%` }}
          viewport={{ once: true, amount: 0.2 }}
          transition={{ duration: 0.75, ease: EASE_OUT_EXPO }}
          className={`h-full rounded-full ${barColor}`}
        />
      </div>
    </div>
  )
}
