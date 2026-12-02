import FormatPhilosophySection from '../components/landing/FormatPhilosophySection'
import HeroSection from '../components/landing/HeroSection'
import WorkflowModesSection from '../components/landing/WorkflowModesSection'
import Footer from '../components/layout/Footer'

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-[var(--color-bg)]">
      <div className="mx-auto flex max-w-[1440px] flex-col gap-16 px-4 pt-[68px] pb-12 sm:px-6 lg:gap-20 lg:pt-3">
        <HeroSection />
        <FormatPhilosophySection />
        <WorkflowModesSection />
        <Footer />
      </div>
    </div>
  )
}
