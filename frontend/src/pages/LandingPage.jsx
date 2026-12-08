import FormatPhilosophySection from '../components/landing/FormatPhilosophySection'
import HeroSection from '../components/landing/HeroSection'
import WorkflowModesSection from '../components/landing/WorkflowModesSection'
import Footer from '../components/layout/Footer'

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-[var(--color-bg)]">
      <div className="mx-auto flex w-full max-w-[2560px] flex-col gap-8 px-4 pt-3 pb-10 sm:px-6 lg:gap-20 lg:pb-12">
        <HeroSection />
        <FormatPhilosophySection />
        <WorkflowModesSection />
        <Footer />
      </div>
    </div>
  )
}
