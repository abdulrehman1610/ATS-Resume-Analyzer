import { animate, motion, useInView } from 'framer-motion'
import { useEffect, useRef, useState } from 'react'

export const EASE_OUT_EXPO = [0.22, 1, 0.36, 1]

export function PageTransition({ children }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      transition={{ duration: 0.28, ease: EASE_OUT_EXPO }}
      className="will-change-[transform,opacity]"
    >
      {children}
    </motion.div>
  )
}

export function ScrollReveal({ children, delay = 0, y = 24, className = '' }) {
  return (
    <motion.div
      initial={{ opacity: 0, y }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.16 }}
      transition={{ duration: 0.55, delay, ease: EASE_OUT_EXPO }}
      className={className}
    >
      {children}
    </motion.div>
  )
}

export function CountUpNumber({ value, duration = 0.9, delay = 0.25, className = '' }) {
  const ref = useRef(null)
  const isInView = useInView(ref, { once: true })
  const [display, setDisplay] = useState(0)

  useEffect(() => {
    if (!isInView) return
    const controls = animate(0, value, {
      duration,
      delay,
      ease: EASE_OUT_EXPO,
      onUpdate: (latest) => setDisplay(Math.round(latest)),
    })
    return () => controls.stop()
  }, [isInView, value, duration, delay])

  return (
    <span ref={ref} className={className}>
      {display}
    </span>
  )
}
