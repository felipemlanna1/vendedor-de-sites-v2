import { useEffect, useState } from 'react'
import { HelmetProvider } from 'react-helmet-async'
import Lenis from 'lenis'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

gsap.registerPlugin(ScrollTrigger)
ScrollTrigger.config({ ignoreMobileResize: true })

// Detect iOS specifically (Safari + Chrome iOS both use WebKit with same ScrollTrigger bugs).
// Android stays on GSAP path — it works fine there.
export const isIOS = typeof window !== 'undefined' && (
  /iPad|iPhone|iPod/.test(navigator.userAgent) ||
  (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)
)
import { useContent } from './data/content'
import Navbar from './components/layout/Navbar'
import Footer from './components/layout/Footer'
import Hero from './components/sections/Hero'
import About from './components/sections/About'
// Stats removed per user request
import Captain from './components/sections/Captain'
import Lifestyle from './components/sections/Lifestyle'
import Services from './components/sections/Services'
import CtaBanner from './components/sections/CtaBanner'
import Products from './components/sections/Products'
import Gallery from './components/sections/Gallery'
import Contact from './components/sections/Contact'
import Faq from './components/sections/Faq'
import JsonLd from './components/seo/JsonLd'
import AdminPanel from './components/sections/AdminPanel'
import FloatingCta from './components/ui/FloatingCta'

const ADMIN_HASH = 'ancorador-admin-7f3k9x'

export default function App() {
  const { content, loading } = useContent()
  const [isAdmin, setIsAdmin] = useState(false)

  useEffect(() => {
    const path = window.location.pathname.replace(/^\//, '')
    if (path === ADMIN_HASH) {
      setIsAdmin(true)
    }
  }, [])

  useEffect(() => {
    if (isAdmin) return

    if (isIOS) {
      // iOS ONLY: replace GSAP ScrollTrigger reveals with IntersectionObserver + CSS.
      // Framer Motion's `whileInView` uses the exact same pattern under the hood —
      // this is the same approach, vanilla, to avoid per-section refactor.
      // Works identically on iOS Safari + iOS Chrome. Android/Desktop untouched.
      document.documentElement.classList.add('ios-mode')
      // Kill any ScrollTriggers sections already registered (they run useEffect before parent)
      ScrollTrigger.getAll().forEach(t => t.kill())

      const io = new IntersectionObserver((entries) => {
        entries.forEach(e => {
          if (!e.isIntersecting) return
          const el = e.target
          io.unobserve(el)
          // Double rAF — canonical WebKit pattern for reliable CSS transitions
          requestAnimationFrame(() => {
            requestAnimationFrame(() => {
              el.style.opacity = '1'
              el.style.transform = 'translate3d(0, 0, 0)'
            })
          })
        })
      }, { rootMargin: '0px 0px -8% 0px', threshold: 0.01 })

      const prepare = (el) => {
        if (el.dataset.iosReveal) return
        el.dataset.iosReveal = '1'
        // Clear any inline opacity/transform from Tailwind/GSAP, then set our initial state
        el.style.setProperty('opacity', '0', 'important')
        el.style.setProperty('transform', 'translate3d(0, 28px, 0)', 'important')
        el.style.setProperty('transition', 'opacity 0.9s cubic-bezier(0.22,1,0.36,1), transform 0.9s cubic-bezier(0.22,1,0.36,1)', 'important')
        el.style.setProperty('will-change', 'opacity, transform')
        // Force reflow so Safari commits initial state before observing
        void el.offsetHeight
        io.observe(el)
      }
      const scan = () => {
        document.querySelectorAll('.opacity-0, [style*="opacity: 0"], [style*="opacity:0"]').forEach(prepare)
      }
      requestAnimationFrame(scan)
      setTimeout(scan, 500)
      const mo = new MutationObserver(scan)
      mo.observe(document.body, { childList: true, subtree: true })
      return () => {
        io.disconnect()
        mo.disconnect()
        document.documentElement.classList.remove('ios-mode')
      }
    }

    // Desktop/Android: Lenis smooth scroll + GSAP integration (UNCHANGED)
    const lenis = new Lenis({
      duration: 0.8,
      easing: (t) => 1 - Math.pow(1 - t, 3),
      smoothWheel: true,
    })
    lenis.on('scroll', ScrollTrigger.update)
    const tickerFn = (time) => lenis.raf(time * 1000)
    gsap.ticker.add(tickerFn)
    gsap.ticker.lagSmoothing(0)
    ScrollTrigger.refresh()
    return () => {
      lenis.destroy()
      gsap.ticker.remove(tickerFn)
    }
  }, [isAdmin])

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[var(--color-background)]">
        <div className="w-8 h-8 border-2 border-[var(--color-primary)] border-t-transparent rounded-full animate-spin" />
      </div>
    )
  }

  if (isAdmin) {
    return <AdminPanel content={content} />
  }

  return (
    <HelmetProvider>
      <JsonLd content={content} />
      <Navbar content={content} />
      <main>
        <Hero content={content} />
        <Captain content={content} />
        <About content={content} />
        <Lifestyle />
        <Services content={content} />
        <CtaBanner content={content} />
        <Products content={content} />
        <Gallery content={content} />
        <Faq />
        <Contact content={content} />
      </main>
      <Footer content={content} />
      <FloatingCta whatsapp={content.business?.whatsapp} />
    </HelmetProvider>
  )
}
