import { AnimatePresence, MotionConfig } from 'framer-motion'
import { useEffect } from 'react'
import { BrowserRouter, Navigate, Route, Routes, useLocation } from 'react-router-dom'
import PillNav from './components/layout/PillNav'
import { PageTransition } from './components/motion/MotionPrimitives'
import AnalyzePage from './pages/AnalyzePage'
import EvaluationPage from './pages/EvaluationPage'
import HowItWorksPage from './pages/HowItWorksPage'
import LandingPage from './pages/LandingPage'
import RankPage from './pages/RankPage'
import ResultsPage from './pages/ResultsPage'

function ScrollToTop() {
  const { pathname } = useLocation()

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' })
  }, [pathname])

  return null
}

function AnimatedRoutes() {
  const location = useLocation()

  return (
    <>
      <ScrollToTop />
      <PillNav />
      <AnimatePresence mode="wait">
        <Routes location={location} key={location.pathname}>
          <Route
            path="/"
            element={
              <PageTransition>
                <LandingPage />
              </PageTransition>
            }
          />
          <Route
            path="/analyze"
            element={
              <PageTransition>
                <AnalyzePage />
              </PageTransition>
            }
          />
          <Route
            path="/results"
            element={
              <PageTransition>
                <ResultsPage />
              </PageTransition>
            }
          />
          <Route
            path="/rank"
            element={
              <PageTransition>
                <RankPage />
              </PageTransition>
            }
          />
          <Route
            path="/how-it-works"
            element={
              <PageTransition>
                <HowItWorksPage />
              </PageTransition>
            }
          />
          <Route
            path="/evaluation"
            element={
              <PageTransition>
                <EvaluationPage />
              </PageTransition>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AnimatePresence>
    </>
  )
}

export default function App() {
  return (
    <MotionConfig reducedMotion="user">
      <BrowserRouter>
        <AnimatedRoutes />
      </BrowserRouter>
    </MotionConfig>
  )
}
