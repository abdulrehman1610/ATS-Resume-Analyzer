import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import AnalyzePage from './pages/AnalyzePage'
import EvaluationPage from './pages/EvaluationPage'
import HowItWorksPage from './pages/HowItWorksPage'
import LandingPage from './pages/LandingPage'
import RankPage from './pages/RankPage'
import ResultsPage from './pages/ResultsPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/analyze" element={<AnalyzePage />} />
        <Route path="/results" element={<ResultsPage />} />
        <Route path="/rank" element={<RankPage />} />
        <Route path="/how-it-works" element={<HowItWorksPage />} />
        <Route path="/evaluation" element={<EvaluationPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
