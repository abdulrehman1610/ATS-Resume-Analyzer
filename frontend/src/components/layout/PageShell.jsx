import Footer from './Footer'
import PillNav from './PillNav'

export default function PageShell({ children }) {
  return (
    <div className="min-h-screen bg-[var(--color-bg)]">
      <div className="mx-auto flex max-w-[1440px] flex-col gap-10 px-4 pt-3 pb-6 sm:px-6 lg:gap-12">
        <PillNav />
        <main className="flex flex-col gap-8">{children}</main>
        <Footer />
      </div>
    </div>
  )
}
