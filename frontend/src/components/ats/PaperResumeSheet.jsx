export default function PaperResumeSheet({ resume, score, formatPenalty }) {
  if (!resume) return null

  return (
    <article className="relative rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-6 shadow-[var(--shadow-card)] sm:p-7">
      <div className="flex flex-wrap items-start justify-between gap-3 border-b border-[var(--color-border)] pb-4">
        <div>
          <h3 className="text-lg font-bold tracking-tight text-[var(--color-ink)]">
            {resume.candidateName}
          </h3>
          <p className="mt-0.5 text-xs text-[var(--color-text-secondary)]">
            {resume.headline} · {resume.location}
          </p>
          {resume.headerNote && (
            <div className="mt-2 inline-flex items-center gap-2 rounded-md border border-[#FECACA] bg-[var(--color-penalty-soft)] px-2.5 py-1 text-[11px] font-medium text-[var(--color-penalty)]">
              <span className="font-mono-num font-bold">{resume.headerNote.penalty}</span>
              <span>{resume.headerNote.label}</span>
            </div>
          )}
        </div>
        {typeof score === 'number' && (
          <div className="rounded-xl bg-[var(--color-ink)] px-3 py-1.5 text-right text-white">
            <div className="font-mono-num text-sm font-bold">{score} / 100</div>
            <div className="font-mono-num text-[10px] text-[var(--color-brand-tint)]">
              Annotated view
            </div>
          </div>
        )}
      </div>

      <div className="mt-5 flex flex-col gap-5 text-xs leading-relaxed text-[var(--color-text-secondary)]">
        <section>
          <h4 className="font-mono-num text-[11px] font-bold uppercase tracking-wider text-[var(--color-text-muted)]">
            Summary
          </h4>
          <p className="mt-1.5 text-[13px] text-[var(--color-ink)]">{resume.summary}</p>
        </section>

        <section>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h4 className="font-mono-num text-[11px] font-bold uppercase tracking-wider text-[var(--color-text-muted)]">
              Skills
            </h4>
            {formatPenalty && (
              <span className="font-mono-num rounded-md border border-[#FECACA] bg-[var(--color-penalty-soft)] px-2 py-0.5 text-[11px] font-bold text-[var(--color-penalty)]">
                {formatPenalty.badge}
              </span>
            )}
          </div>
          <div
            className={`mt-2 rounded-xl p-3 ${
              formatPenalty
                ? 'border-2 border-dashed border-[var(--color-penalty)] bg-[var(--color-penalty-soft)]/50'
                : 'border border-[var(--color-border)] bg-[var(--color-bg)]'
            }`}
          >
            <div className="flex flex-wrap gap-1.5">
              {resume.skills.map((item) => (
                <span
                  key={item.name}
                  className={`rounded-md px-2 py-0.5 text-xs font-medium ${
                    item.matched
                      ? 'bg-[var(--color-brand-soft)] text-[var(--color-brand)] ring-1 ring-inset ring-[#BFDBFE]'
                      : 'bg-white text-[var(--color-text-secondary)] ring-1 ring-inset ring-[var(--color-border)]'
                  }`}
                >
                  {item.name}
                </span>
              ))}
            </div>
            {formatPenalty && (
              <div className="mt-2.5 border-t-2 border-[var(--color-penalty)] pt-2 text-[11px] font-medium text-[var(--color-penalty)]">
                {formatPenalty.note}
              </div>
            )}
          </div>
        </section>

        <section>
          <h4 className="font-mono-num text-[11px] font-bold uppercase tracking-wider text-[var(--color-text-muted)]">
            Experience
          </h4>
          <div className="mt-2 flex flex-col gap-3.5">
            {resume.experience.map((role) => (
              <div key={`${role.title}-${role.company}`}>
                <div className="flex flex-wrap items-baseline justify-between gap-2">
                  <span className="text-[13px] font-semibold text-[var(--color-ink)]">
                    {role.title} — {role.company}
                  </span>
                  <span className="font-mono-num text-[11px] text-[var(--color-text-muted)]">
                    {role.dates}
                  </span>
                </div>
                <ul className="mt-1.5 flex list-disc flex-col gap-1.5 pl-4">
                  {role.bullets.map((bullet, idx) => (
                    <li key={idx} className="text-[12.5px] text-[var(--color-text-secondary)]">
                      <span>{bullet.text}</span>
                      {bullet.annotation && (
                        <span className="ml-1.5 inline-block rounded bg-[var(--color-penalty-soft)] px-1.5 py-0.5 font-mono-num text-[10.5px] font-semibold text-[var(--color-penalty)]">
                          {bullet.annotation}
                        </span>
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </section>

        <section>
          <h4 className="font-mono-num text-[11px] font-bold uppercase tracking-wider text-[var(--color-text-muted)]">
            Education
          </h4>
          <div className="mt-1.5 flex flex-wrap items-baseline justify-between gap-2">
            <span className="text-[13px] font-semibold text-[var(--color-ink)]">
              {resume.education.degree}
            </span>
            <span className="font-mono-num text-[11px] text-[var(--color-text-muted)]">
              {resume.education.year}
            </span>
          </div>
          <p className="text-xs text-[var(--color-text-secondary)]">
            {resume.education.institution}
          </p>
        </section>
      </div>
    </article>
  )
}
