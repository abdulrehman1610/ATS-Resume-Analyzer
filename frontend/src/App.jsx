import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import PageShell from './components/layout/PageShell'
import AnalyzePage from './pages/AnalyzePage'
import LandingPage from './pages/LandingPage'
import ResultsPage from './pages/ResultsPage'

function PlaceholderPage({ title }) {
  return (
    <PageShell>
      <div className="rounded-[28px] border border-[var(--color-border)] bg-[var(--color-surface)] p-10">
        <p className="font-mono-num text-xs font-semibold uppercase tracking-wider text-[var(--color-brand)]">
          ATS Resume Analyzer
        </p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">{title}</h1>
      </div>
    </PageShell>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/analyze" element={<AnalyzePage />} />
        <Route path="/results" element={<ResultsPage />} />
        <Route path="/rank" element={<PlaceholderPage title="Rank resumes" />} />
        <Route path="/how-it-works" element={<PlaceholderPage title="How scoring works" />} />
        <Route path="/evaluation" element={<PlaceholderPage title="Evaluation" />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
