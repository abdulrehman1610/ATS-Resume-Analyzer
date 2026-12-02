import Footer from './Footer'

export default function PageShell({ children }) {
  return (
    <div className="min-h-screen bg-[var(--color-bg)]">
      <div className="mx-auto flex max-w-[1440px] flex-col gap-10 px-4 pt-[72px] pb-8 sm:px-6 sm:pt-[76px] lg:gap-12">
        <main className="flex flex-col gap-8">{children}</main>
        <Footer />
      </div>
    </div>
  )
}
