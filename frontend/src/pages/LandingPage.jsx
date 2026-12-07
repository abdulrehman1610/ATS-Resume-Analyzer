import FormatPhilosophySection from '../components/landing/FormatPhilosophySection'
import HeroSection from '../components/landing/HeroSection'
import WorkflowModesSection from '../components/landing/WorkflowModesSection'
import Footer from '../components/layout/Footer'

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-[var(--color-bg)]">
      {/* Full-width hero band: the desktop hero scales to the viewport (see HeroSection) */}
      <div className="w-full px-4 pt-3 sm:px-6 lg:px-3">
        <HeroSection />
      </div>

      <div className="mx-auto flex max-w-[1440px] flex-col gap-8 px-4 pt-8 pb-10 sm:px-6 lg:gap-20 lg:pt-20 lg:pb-12">
        <FormatPhilosophySection />
        <WorkflowModesSection />
        <Footer />
      </div>
    </div>
  )
}
