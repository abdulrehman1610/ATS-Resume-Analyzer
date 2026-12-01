import { AnimatePresence, motion } from 'framer-motion'
import { FileCheck, Menu, X } from 'lucide-react'
import { useState } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'
import { EASE_OUT_EXPO } from '../motion/MotionPrimitives'
import PillButton from '../ui/PillButton'

const NAV_LINKS = [
  { to: '/', label: 'Home' },
  { to: '/how-it-works', label: 'How scoring works' },
  { to: '/evaluation', label: 'Evaluation' },
  { to: '/rank', label: 'Rank resumes' },
]

export default function PillNav() {
  const [menuOpen, setMenuOpen] = useState(false)
  const { pathname } = useLocation()

  return (
    <header className="w-full">
      <nav
        aria-label="Primary navigation"
        className="flex items-center justify-between gap-4 rounded-full border border-[var(--color-border)] bg-[var(--color-surface)] px-4 py-2.5 shadow-[var(--shadow-card)] sm:px-5"
      >
        <Link
          to="/"
          className="group flex items-center gap-2.5 text-sm font-bold tracking-[-0.01em] text-[var(--color-ink)]"
        >
          <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-[var(--color-brand)] text-white transition-transform duration-200 group-hover:scale-105">
            <FileCheck className="h-4 w-4" strokeWidth={2.2} />
          </span>
          <span>ATS Resume Analyzer</span>
        </Link>

        <div className="hidden items-center gap-1 md:flex">
          {NAV_LINKS.map((item) => {
            const isActive = item.to === '/' ? pathname === '/' : pathname.startsWith(item.to)
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === '/'}
                className={`relative rounded-full px-3.5 py-2 text-sm font-medium transition-colors ${
                  isActive
                    ? 'font-semibold text-[var(--color-brand)]'
                    : 'text-[var(--color-text-secondary)] hover:text-[var(--color-ink)]'
                }`}
              >
                {isActive && (
                  <motion.span
                    layoutId="nav-active-pill"
                    transition={{ type: 'spring', stiffness: 420, damping: 34 }}
                    className="absolute inset-0 -z-0 rounded-full bg-[var(--color-brand-soft)]"
                  />
                )}
                <span className="relative z-10">{item.label}</span>
              </NavLink>
            )
          })}
        </div>

        <div className="hidden items-center gap-2 md:flex">
          <PillButton to="/analyze" variant="primary" size="sm">
            Analyze resume
          </PillButton>
        </div>

        <button
          type="button"
          onClick={() => setMenuOpen((prev) => !prev)}
          className="flex h-9 w-9 cursor-pointer items-center justify-center rounded-full border border-[var(--color-border)] text-[var(--color-ink)] transition-transform active:scale-95 md:hidden"
          aria-label="Toggle navigation menu"
          aria-expanded={menuOpen}
        >
          {menuOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
        </button>
      </nav>

      <AnimatePresence>
        {menuOpen && (
          <motion.div
            initial={{ opacity: 0, y: -8, scale: 0.98 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -8, scale: 0.98 }}
            transition={{ duration: 0.2, ease: EASE_OUT_EXPO }}
            className="mt-2 flex flex-col gap-1 rounded-[20px] border border-[var(--color-border)] bg-[var(--color-surface)] p-3 shadow-[var(--shadow-card)] md:hidden"
          >
            {NAV_LINKS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === '/'}
                onClick={() => setMenuOpen(false)}
                className={({ isActive }) =>
                  `rounded-xl px-3.5 py-2.5 text-sm font-medium transition-colors ${
                    isActive
                      ? 'bg-[var(--color-brand-soft)] font-semibold text-[var(--color-brand)]'
                      : 'text-[var(--color-text-secondary)]'
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
            <div className="mt-2 border-t border-[var(--color-border)] pt-2">
              <PillButton
                to="/analyze"
                variant="primary"
                size="md"
                className="w-full"
                onClick={() => setMenuOpen(false)}
              >
                Analyze resume
              </PillButton>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  )
}
