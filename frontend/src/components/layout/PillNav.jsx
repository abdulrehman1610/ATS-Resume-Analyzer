import { AnimatePresence, motion } from 'framer-motion'
import { FileCheck, Menu, X } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'
import { EASE_OUT_EXPO } from '../motion/easing'
import PillButton from '../ui/PillButton'

const LEFT_LINKS = [
  { to: '/', label: 'Home' },
  { to: '/how-it-works', label: 'How scoring works' },
]

const RIGHT_LINKS = [
  { to: '/evaluation', label: 'Evaluation' },
  { to: '/rank', label: 'Rank resumes' },
]

const ALL_LINKS = [...LEFT_LINKS, ...RIGHT_LINKS]

export default function PillNav() {
  const { pathname } = useLocation()
  const [openOnPath, setOpenOnPath] = useState(null)
  const [isScrolled, setIsScrolled] = useState(false)

  const menuOpen = openOnPath === pathname

  useEffect(() => {
    const onScroll = () => {
      setIsScrolled(window.scrollY > 32)
    }
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [pathname])

  // On desktop Home at the very top, dock transparently into the Hero's top-center white notch
  const isHeroDocked = pathname === '/' && !isScrolled

  const isLinkActive = (to) => (to === '/' ? pathname === '/' : pathname.startsWith(to))

  const renderDesktopLink = (item) => {
    const active = isLinkActive(item.to)
    return (
      <NavLink
        key={item.to}
        to={item.to}
        end={item.to === '/'}
        className={`relative rounded-full px-3.5 py-1.5 text-[13px] font-medium whitespace-nowrap transition-colors duration-200 xl:px-4 xl:text-sm ${
          isHeroDocked
            ? active
              ? 'font-semibold text-white'
              : 'text-white/85 hover:text-white'
            : active
              ? 'font-semibold text-[var(--color-brand)]'
              : 'text-[var(--color-text-secondary)] hover:text-[var(--color-ink)]'
        }`}
      >
        {active && (
          <motion.span
            layoutId="nav-active-pill"
            transition={{ type: 'spring', stiffness: 420, damping: 34 }}
            className={`absolute inset-0 -z-0 rounded-full transition-colors duration-200 ${
              isHeroDocked
                ? 'border border-[var(--color-glass-border)] bg-[var(--color-glass-bg)] backdrop-blur-sm'
                : 'bg-[var(--color-brand-soft)]'
            }`}
          />
        )}
        <span className="relative z-10">{item.label}</span>
      </NavLink>
    )
  }

  return (
    <header className="pointer-events-none fixed inset-x-0 top-3 z-50">
      <div className="mx-auto max-w-[1440px] px-4 sm:px-6">
        <nav
          aria-label="Primary navigation"
          className={`pointer-events-auto flex h-12 items-center justify-between rounded-full px-3.5 transition-all duration-300 ease-out sm:px-5 lg:grid lg:h-[46px] lg:grid-cols-[1fr_auto_1fr] lg:px-6 xl:h-[52px] ${
            isHeroDocked
              ? 'border border-[var(--color-border)] bg-white/95 shadow-[var(--shadow-card)] backdrop-blur-md lg:border-transparent lg:bg-transparent lg:shadow-none lg:backdrop-blur-none'
              : 'border border-[var(--color-border)] bg-white/92 shadow-[var(--shadow-card)] backdrop-blur-md'
          }`}
        >
          {/* Left Zone (Desktop): Home & How scoring works */}
          <div className="hidden items-center justify-start gap-1 lg:flex xl:gap-2">
            {LEFT_LINKS.map(renderDesktopLink)}
          </div>

          {/* Center Zone: Brand Logo (centered inside Hero white notch on lg+, left-aligned on mobile) */}
          <Link
            to="/"
            className="group flex items-center gap-2 text-[13px] font-bold tracking-[-0.01em] text-[var(--color-ink)] xl:text-sm"
          >
            <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-[6px] bg-[var(--color-brand)] text-white transition-transform duration-200 group-hover:scale-105">
              <FileCheck className="h-3.5 w-3.5" strokeWidth={2.3} />
            </span>
            <span className="whitespace-nowrap">ATS Resume Analyzer</span>
          </Link>

          {/* Right Zone (Desktop): Evaluation, Rank resumes & Analyze CTA */}
          <div className="hidden items-center justify-end gap-1 lg:flex xl:gap-2">
            {RIGHT_LINKS.map(renderDesktopLink)}
            <PillButton
              to="/analyze"
              variant={isHeroDocked ? 'secondary' : 'primary'}
              size="sm"
              className="ml-1.5 h-[36px] px-4 xl:h-[38px] xl:px-5"
            >
              Analyze resume
            </PillButton>
          </div>

          {/* Mobile Menu Button */}
          <button
            type="button"
            onClick={() => setOpenOnPath(menuOpen ? null : pathname)}
            className="flex h-8 w-8 cursor-pointer items-center justify-center rounded-full border border-[var(--color-border)] text-[var(--color-ink)] transition-transform active:scale-95 lg:hidden"
            aria-label="Toggle navigation menu"
            aria-expanded={menuOpen}
          >
            {menuOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </button>
        </nav>

        {/* Mobile Dropdown Drawer */}
        <AnimatePresence>
          {menuOpen && (
            <motion.div
              initial={{ opacity: 0, y: -8, scale: 0.98 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: -8, scale: 0.98 }}
              transition={{ duration: 0.2, ease: EASE_OUT_EXPO }}
              className="pointer-events-auto mt-2 flex flex-col gap-1 rounded-[20px] border border-[var(--color-border)] bg-white/95 p-3 shadow-[var(--shadow-overlay)] backdrop-blur-md lg:hidden"
            >
              {ALL_LINKS.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === '/'}
                  onClick={() => setOpenOnPath(null)}
                  className={({ isActive }) =>
                    `rounded-xl px-3.5 py-2.5 text-sm font-medium transition-colors ${
                      isActive
                        ? 'bg-[var(--color-brand-soft)] font-semibold text-[var(--color-brand)]'
                        : 'text-[var(--color-text-secondary)] hover:bg-[var(--color-bg)]'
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
                  onClick={() => setOpenOnPath(null)}
                >
                  Analyze resume
                </PillButton>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </header>
  )
}
