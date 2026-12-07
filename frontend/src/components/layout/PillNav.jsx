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

// Optical curved-bevel displacement map: neutral #808080 center keeps text sharp while outer pill walls bend background pixels
const LENS_MAP_SVG = encodeURIComponent(
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 60" preserveAspectRatio="none">
    <defs>
      <linearGradient id="gx" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="rgb(245,128,128)" />
        <stop offset="3.5%" stop-color="rgb(128,128,128)" />
        <stop offset="96.5%" stop-color="rgb(128,128,128)" />
        <stop offset="100%" stop-color="rgb(12,128,128)" />
      </linearGradient>
      <linearGradient id="gy" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="rgba(128,248,128,0.95)" />
        <stop offset="22%" stop-color="rgba(128,128,128,0)" />
        <stop offset="78%" stop-color="rgba(128,128,128,0)" />
        <stop offset="100%" stop-color="rgba(128,10,128,0.95)" />
      </linearGradient>
      <filter id="soft">
        <feGaussianBlur stdDeviation="3.5" />
      </filter>
    </defs>
    <rect width="1000" height="60" fill="#808080" />
    <rect width="1000" height="60" rx="30" fill="url(#gx)" />
    <rect width="1000" height="60" rx="30" fill="url(#gy)" />
    <rect x="16" y="9" width="968" height="42" rx="21" fill="#808080" filter="url(#soft)" />
  </svg>`,
)

const LENS_MAP_URI = `data:image/svg+xml,${LENS_MAP_SVG}`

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
              ? 'font-semibold text-[var(--color-ink)]'
              : 'text-[#18181B]/85 hover:text-[var(--color-ink)]'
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
    <header
      className={`pointer-events-none fixed inset-x-0 z-50 transition-all duration-300 ${
        isHeroDocked ? 'top-5 lg:top-3' : 'top-3'
      }`}
    >
      {/* Hidden SVG Optical Curved-Meniscus Lens Filter */}
      <svg aria-hidden="true" className="pointer-events-none absolute h-0 w-0 overflow-hidden">
        <defs>
          <filter
            id="liquid-glass-lens"
            x="-5%"
            y="-15%"
            width="110%"
            height="130%"
            colorInterpolationFilters="sRGB"
          >
            <feImage
              href={LENS_MAP_URI}
              x="0%"
              y="0%"
              width="100%"
              height="100%"
              preserveAspectRatio="none"
              result="lensMap"
            />
            <feDisplacementMap
              in="SourceGraphic"
              in2="lensMap"
              scale="15"
              xChannelSelector="R"
              yChannelSelector="G"
            />
          </filter>
        </defs>
      </svg>

      <div
        className={`nav-wrap ${
          isHeroDocked
            ? 'nav-wrap-hero mx-auto max-w-[1440px] px-4 sm:px-6'
            : 'mx-auto max-w-[1440px] px-4 sm:px-6'
        }`}
      >
        <nav
          ref={navRef}
          onMouseMove={handleMouseMove}
          aria-label="Primary navigation"
          className={`group/nav pointer-events-auto relative flex h-12 items-center justify-between overflow-hidden rounded-full pl-4 pr-2 transition-all duration-300 ease-out sm:pl-5 sm:pr-2.5 lg:grid lg:h-[52px] lg:grid-cols-[1fr_auto_1fr] ${
            isHeroDocked
              ? 'liquid-glass-bar liquid-glass-docked-desktop mx-2 px-3 sm:mx-3 lg:mx-0 lg:overflow-visible lg:px-6'
              : 'liquid-glass-bar lg:mx-4 lg:pl-5 lg:pr-2'
          }`}
        >
          {/* Interactive specular glass sheen following cursor */}
          {!isHeroDocked && (
            <span
              aria-hidden="true"
              className="pointer-events-none absolute inset-0 rounded-full opacity-0 transition-opacity duration-300 group-hover/nav:opacity-100"
              style={{
                background:
                  'radial-gradient(240px circle at var(--glass-x, 50%) var(--glass-y, 50%), rgba(255,255,255,0.45), transparent 68%)',
              }}
            />
          )}

          {/* Left Zone (Desktop): Home & How scoring works */}
          <div className="relative z-10 hidden items-center justify-start gap-1 lg:flex xl:gap-2">
            {LEFT_LINKS.map(renderDesktopLink)}
          </div>

          {/* Center Zone: Brand Logo */}
          <Link
            to="/"
            className={`group relative z-10 flex items-center gap-2 text-[13px] font-bold tracking-[-0.01em] transition-colors xl:text-sm ${
              isHeroDocked ? 'text-white lg:text-[var(--color-ink)]' : 'text-[var(--color-ink)]'
            }`}
          >
            <span
              className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-[8px] transition-transform duration-200 group-hover:scale-105 lg:h-6 lg:w-6 lg:rounded-[6px] ${
                isHeroDocked
                  ? 'bg-white text-[var(--color-brand)] shadow-[0_2px_8px_rgba(11,11,15,0.16)] lg:bg-[var(--color-brand)] lg:text-white'
                  : 'bg-[var(--color-brand)] text-white shadow-[0_2px_8px_rgba(37,99,235,0.3)]'
              }`}
            >
              <FileCheck className="h-4 w-4 lg:h-3.5 lg:w-3.5" strokeWidth={2.3} />
            </span>
            <span className="whitespace-nowrap">ATS Resume Analyzer</span>
          </Link>

          {/* Right Zone (Desktop): Evaluation, Rank resumes & concentric Analyze CTA */}
          <div className="relative z-10 hidden items-center justify-end gap-1 lg:flex xl:gap-2">
            {RIGHT_LINKS.map(renderDesktopLink)}
            <PillButton
              to="/analyze"
              variant={isHeroDocked ? 'secondary' : 'primary'}
              size="sm"
              className="ml-2 h-[38px] px-5 shadow-[0_3px_10px_rgba(11,11,15,0.18)] xl:h-[40px] xl:px-5"
            >
              Analyze resume
            </PillButton>
          </div>

          {/* Mobile Menu Button */}
          <button
            type="button"
            onClick={() => setOpenOnPath(menuOpen ? null : pathname)}
            className={`relative z-10 flex h-9 w-9 cursor-pointer items-center justify-center rounded-full transition-transform active:scale-95 lg:hidden ${
              isHeroDocked
                ? 'liquid-glass-droplet-hero text-white'
                : 'liquid-glass-droplet text-[var(--color-ink)]'
            }`}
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
              className="liquid-glass-bar pointer-events-auto relative mt-2 flex flex-col gap-1 rounded-[24px] p-3 lg:hidden"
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
                        ? 'liquid-glass-droplet font-semibold text-[var(--color-ink)]'
                        : 'text-[#3F3F46] hover:bg-white/40 hover:text-[var(--color-ink)]'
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
