import { AnimatePresence, motion } from 'framer-motion'
import { FileCheck, Menu, X } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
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
  const navRef = useRef(null)

  const menuOpen = openOnPath === pathname

  useEffect(() => {
    const onScroll = () => {
      setIsScrolled(window.scrollY > 24)
    }
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [pathname])

  const isHeroDocked = pathname === '/' && !isScrolled

  const isLinkActive = (to) => (to === '/' ? pathname === '/' : pathname.startsWith(to))

  const handleMouseMove = (event) => {
    const el = navRef.current
    if (!el) return
    const rect = el.getBoundingClientRect()
    el.style.setProperty('--glass-x', `${event.clientX - rect.left}px`)
    el.style.setProperty('--glass-y', `${event.clientY - rect.top}px`)
  }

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
              : 'text-white/90 hover:text-white'
            : active
              ? 'font-semibold text-[var(--color-brand)]'
              : 'text-[var(--color-ink)]/80 hover:text-[var(--color-ink)]'
        }`}
      >
        {active && (
          <motion.span
            layoutId="nav-active-pill"
            transition={{ type: 'spring', stiffness: 380, damping: 30, mass: 0.7 }}
            className={`absolute inset-0 -z-0 rounded-full transition-all duration-300 ${
              isHeroDocked ? 'liquid-glass-droplet-hero' : 'liquid-glass-droplet'
            }`}
          />
        )}
        <span className="relative z-10">{item.label}</span>
      </NavLink>
    )
  }

  return (
    <header className="pointer-events-none fixed inset-x-0 top-3 z-50">
      {/* Hidden SVG Optical Refraction Filter for Liquid Glass */}
      <svg aria-hidden="true" className="pointer-events-none absolute h-0 w-0 overflow-hidden">
        <defs>
          <filter id="liquid-glass-refract" x="-10%" y="-10%" width="120%" height="120%">
            <feTurbulence
              type="fractalNoise"
              baseFrequency="0.012 0.045"
              numOctaves="2"
              seed="7"
              result="noise"
            />
            <feGaussianBlur in="noise" stdDeviation="2.2" result="smoothNoise" />
            <feDisplacementMap
              in="SourceGraphic"
              in2="smoothNoise"
              scale="7"
              xChannelSelector="R"
              yChannelSelector="G"
            />
          </filter>
        </defs>
      </svg>

      <div className="mx-auto max-w-[1440px] px-4 sm:px-6">
        <nav
          ref={navRef}
          onMouseMove={handleMouseMove}
          aria-label="Primary navigation"
          className={`group/nav pointer-events-auto relative flex h-12 items-center justify-between overflow-hidden rounded-full px-3.5 transition-all duration-300 ease-out sm:px-5 lg:grid lg:h-[48px] lg:grid-cols-[1fr_auto_1fr] lg:px-3 xl:h-[52px] xl:px-4 ${
            isHeroDocked
              ? 'liquid-glass-bar lg:overflow-visible lg:!border-transparent lg:!bg-transparent lg:!shadow-none lg:![backdrop-filter:none]'
              : 'liquid-glass-bar'
          }`}
        >
          {/* Interactive specular cursor sheen on full Liquid Glass bar */}
          {!isHeroDocked && (
            <span
              aria-hidden="true"
              className="pointer-events-none absolute inset-0 rounded-full opacity-0 transition-opacity duration-300 group-hover/nav:opacity-100"
              style={{
                background:
                  'radial-gradient(220px circle at var(--glass-x, 50%) var(--glass-y, 50%), rgba(255,255,255,0.55), transparent 70%)',
              }}
            />
          )}

          {/* Left Zone (Desktop): Home & How scoring works */}
          <div className="relative z-10 hidden items-center justify-start lg:flex">
            <div
              className={`flex items-center gap-1 rounded-full transition-all duration-300 xl:gap-1.5 ${
                isHeroDocked ? 'liquid-glass-capsule-hero p-1' : 'p-0.5'
              }`}
            >
              {LEFT_LINKS.map(renderDesktopLink)}
            </div>
          </div>

          {/* Center Zone: Brand Logo */}
          <Link
            to="/"
            className="group relative z-10 flex items-center gap-2 text-[13px] font-bold tracking-[-0.01em] text-[var(--color-ink)] xl:text-sm"
          >
            <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-[6px] bg-[var(--color-brand)] text-white shadow-[0_2px_8px_rgba(37,99,235,0.35)] transition-transform duration-200 group-hover:scale-105">
              <FileCheck className="h-3.5 w-3.5" strokeWidth={2.3} />
            </span>
            <span className="whitespace-nowrap">ATS Resume Analyzer</span>
          </Link>

          {/* Right Zone (Desktop): Evaluation, Rank resumes & Analyze CTA */}
          <div className="relative z-10 hidden items-center justify-end lg:flex">
            <div
              className={`flex items-center gap-1 rounded-full transition-all duration-300 xl:gap-1.5 ${
                isHeroDocked ? 'liquid-glass-capsule-hero p-1 pl-2' : 'p-0.5'
              }`}
            >
              {RIGHT_LINKS.map(renderDesktopLink)}
              <PillButton
                to="/analyze"
                variant={isHeroDocked ? 'secondary' : 'primary'}
                size="sm"
                className="ml-1 h-[34px] px-4 shadow-[0_2px_10px_rgba(11,11,15,0.12)] xl:h-[36px] xl:px-5"
              >
                Analyze resume
              </PillButton>
            </div>
          </div>

          {/* Mobile Menu Button */}
          <button
            type="button"
            onClick={() => setOpenOnPath(menuOpen ? null : pathname)}
            className="liquid-glass-droplet relative z-10 flex h-8 w-8 cursor-pointer items-center justify-center rounded-full text-[var(--color-ink)] transition-transform active:scale-95 lg:hidden"
            aria-label="Toggle navigation menu"
            aria-expanded={menuOpen}
          >
            {menuOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </button>
        </nav>

        {/* Mobile Liquid Glass Dropdown Drawer */}
        <AnimatePresence>
          {menuOpen && (
            <motion.div
              initial={{ opacity: 0, y: -8, scale: 0.98 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: -8, scale: 0.98 }}
              transition={{ duration: 0.2, ease: EASE_OUT_EXPO }}
              className="liquid-glass-bar pointer-events-auto mt-2 flex flex-col gap-1 rounded-[22px] p-3 lg:hidden"
            >
              {ALL_LINKS.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === '/'}
                  onClick={() => setOpenOnPath(null)}
                  className={({ isActive }) =>
                    `rounded-xl px-3.5 py-2.5 text-sm font-medium transition-all ${
                      isActive
                        ? 'liquid-glass-droplet font-semibold text-[var(--color-brand)]'
                        : 'text-[var(--color-ink)]/80 hover:bg-white/40 hover:text-[var(--color-ink)]'
                    }`
                  }
                >
                  {item.label}
                </NavLink>
              ))}
              <div className="mt-2 border-t border-white/50 pt-2">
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
