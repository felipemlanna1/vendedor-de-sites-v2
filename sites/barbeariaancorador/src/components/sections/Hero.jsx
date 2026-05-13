import { useEffect, useRef } from 'react'
import { useTranslation } from 'react-i18next'
import gsap from 'gsap'
import { motion } from 'motion/react'
import { MessageCircle } from 'lucide-react'

export default function Hero({ content }) {
  const { t } = useTranslation()
  const sectionRef = useRef(null)

  useEffect(() => {
    const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches

    const ctx = gsap.context(() => {
      const q = (s) => sectionRef.current?.querySelector(s)
      const qa = (s) => sectionRef.current?.querySelectorAll(s)

      if (prefersReduced) {
        gsap.set(qa('[data-animate]'), { opacity: 1, y: 0, scale: 1 })
        gsap.set(qa('.hero-line'), { scaleX: 1, opacity: 1 })
        gsap.set(q('.hero-intro'), { display: 'none' })
        gsap.set(q('.hero-video-wrap'), { opacity: 1 })
        return
      }

      const tl = gsap.timeline({ defaults: { ease: 'power2.out' } })

      // === INTRO SEQUENCE ===
      // 1. Intro text appears letter by letter
      tl.fromTo(qa('.intro-char'),
        { opacity: 0, y: 8 },
        { opacity: 1, y: 0, duration: 0.04, stagger: 0.06, ease: 'power1.out' },
        0.5
      )

      // 2. Hold the intro text
      .to({}, { duration: 1.2 })

      // 3. Intro fades out and slides up
      .to(q('.hero-intro'), {
        opacity: 0, y: -30, duration: 0.8, ease: 'power2.inOut',
        onComplete: () => {
          if (q('.hero-intro')) q('.hero-intro').style.display = 'none'
        }
      })

      // === MAIN HERO REVEAL ===
      // 4. Video fades in
      .fromTo(q('.hero-video-wrap'), { opacity: 0 }, { opacity: 1, duration: 1.5 }, '-=0.4')

      // 5. Corners
      .fromTo(qa('.hero-corner'), { opacity: 0 }, { opacity: 0.5, duration: 0.5, stagger: 0.05 }, '-=0.8')

      // 6. Logo scales in
      .fromTo(q('.hero-logo'),
        { opacity: 0, scale: 0.6 },
        { opacity: 1, scale: 1, duration: 0.6, ease: 'back.out(1.5)' },
        '-=0.4'
      )

      // 7. Lines expand
      .fromTo(qa('.hero-line'), { scaleX: 0, opacity: 0 }, { scaleX: 1, opacity: 1, duration: 0.5 }, '-=0.2')

      // 8. Title
      .fromTo(q('.hero-title-1'), { opacity: 0, y: 15 }, { opacity: 1, y: 0, duration: 0.5 }, '-=0.2')
      .fromTo(q('.hero-title-2'), { opacity: 0, y: 15 }, { opacity: 1, y: 0, duration: 0.5 }, '-=0.3')

      // 9. Tagline + subtitle
      .fromTo(q('.hero-tagline'), { opacity: 0 }, { opacity: 1, duration: 0.4 }, '-=0.2')
      .fromTo(q('.hero-subtitle'), { opacity: 0 }, { opacity: 1, duration: 0.4 }, '-=0.2')

      // 10. CTA
      .fromTo(q('.hero-cta'), { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.5 }, '-=0.1')

      // 11. Scroll
      .fromTo(q('.hero-scroll'), { opacity: 0 }, { opacity: 0.5, duration: 0.6 }, '-=0.2')

      // Ambient: logo glow pulse
      gsap.to(q('.hero-logo-glow'), {
        opacity: 0.2, scale: 1.3, duration: 2.5, repeat: -1, yoyo: true, ease: 'sine.inOut'
      })

    }, sectionRef)

    return () => ctx.revert()
  }, [])

  // Split intro text into individual characters for animation
  const introText = t('hero.welcome') || 'Bem-vindo a bordo.'
  const introChars = introText.split('').map((char, i) => (
    <span key={i} className="intro-char inline-block" style={{ opacity: 0 }}>
      {char === ' ' ? '\u00A0' : char}
    </span>
  ))

  return (
    <section
      ref={sectionRef}
      className="relative flex flex-col items-center justify-center overflow-hidden"
      style={{
        background: 'var(--color-background)',
        minHeight: '100dvh',
        paddingTop: '5rem',
      }}
    >
      {/* === INTRO OVERLAY === */}
      <div
        className="hero-intro absolute inset-0 z-30 flex items-center justify-center"
        style={{ background: 'var(--color-background)' }}
      >
        <p
          className="text-xl md:text-3xl italic tracking-wide text-center px-8"
          style={{
            fontFamily: 'var(--font-display)',
            color: 'var(--color-primary)',
            lineHeight: 1.6,
          }}
        >
          {introChars}
        </p>
      </div>

      {/* Video background */}
      <div className="hero-video-wrap absolute inset-0 z-0" style={{ opacity: 0 }}>
        <video
          autoPlay
          muted
          loop
          playsInline
          className="absolute inset-0 w-full h-full object-cover"
          style={{ filter: 'blur(1.5px) saturate(0.85)', transform: 'scale(1.05)' }}
          poster="/images/experiencia-kid.jpg"
        >
          <source src="/images/hero-video.mp4" type="video/mp4" />
        </video>
        {/* Heavy overlay to mask low resolution */}
        <div
          className="absolute inset-0"
          style={{
            background: 'linear-gradient(to bottom, rgba(10,10,10,0.78) 0%, rgba(10,10,10,0.6) 40%, rgba(10,10,10,0.82) 100%)',
          }}
        />
        {/* Film grain texture */}
        <div
          className="absolute inset-0 pointer-events-none"
          style={{
            backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")`,
            opacity: 0.06,
            mixBlendMode: 'overlay',
          }}
        />
      </div>

      {/* Corner ornaments */}
      <div className="hero-corner absolute top-[5.5rem] left-5 md:left-8 w-8 h-8 md:w-12 md:h-12 border-t border-l" style={{ borderColor: 'var(--color-primary)', opacity: 0 }} />
      <div className="hero-corner absolute top-[5.5rem] right-5 md:right-8 w-8 h-8 md:w-12 md:h-12 border-t border-r" style={{ borderColor: 'var(--color-primary)', opacity: 0 }} />
      <div className="hero-corner absolute bottom-5 left-5 md:left-8 w-8 h-8 md:w-12 md:h-12 border-b border-l" style={{ borderColor: 'var(--color-primary)', opacity: 0 }} />
      <div className="hero-corner absolute bottom-5 right-5 md:right-8 w-8 h-8 md:w-12 md:h-12 border-b border-r" style={{ borderColor: 'var(--color-primary)', opacity: 0 }} />

      {/* Content */}
      <div className="relative z-10 flex flex-col items-center text-center px-8 md:px-16 max-w-3xl mx-auto">

        {/* Logo */}
        <div className="relative hero-logo mb-6 md:mb-8" style={{ opacity: 0 }}>
          <div
            className="hero-logo-glow absolute inset-0 rounded-full opacity-0 pointer-events-none"
            style={{ background: 'radial-gradient(circle, rgba(200,164,92,0.25) 0%, transparent 70%)', transform: 'scale(2.5)' }}
          />
          <img
            src="/images/logo-profile-hd.jpg"
            alt="Logo Barbearia Ancorador — barbearia clássica Lagoa da Conceição Florianópolis"
            className="relative w-64 h-64 md:w-56 md:h-56 lg:w-64 lg:h-64 rounded-full object-cover"
            style={{ border: '2px solid var(--color-primary)', boxShadow: '0 0 60px rgba(200,164,92,0.2)' }}
            fetchPriority="high"
          />
        </div>

        {/* Line top */}
        <div className="hero-line w-14 md:w-36 h-[2px] mb-5 md:mb-7 origin-center" style={{ background: 'var(--color-primary)', transform: 'scaleX(0)' }} />

        {/* Title */}
        <h1 style={{ fontFamily: 'var(--font-display)', color: 'var(--color-primary)', textShadow: '0 2px 30px rgba(0,0,0,0.5)' }}>
          <span className="hero-title-1 block text-3xl sm:text-5xl md:text-4xl lg:text-5xl tracking-[0.2em] md:tracking-[0.25em] leading-none mb-2 md:mb-3" style={{ opacity: 0 }}>
            BARBEARIA
          </span>
          <span className="hero-title-2 block text-3xl sm:text-5xl md:text-4xl lg:text-5xl tracking-[0.2em] md:tracking-[0.25em] leading-none" style={{ opacity: 0 }}>
            ANCORADOR
          </span>
        </h1>

        {/* Line mid */}
        <div className="hero-line w-14 md:w-36 h-[2px] mt-5 md:mt-7 mb-4 md:mb-5 origin-center" style={{ background: 'var(--color-primary)', transform: 'scaleX(0)' }} />

        {/* Tagline */}
        <p className="hero-tagline text-[10px] md:text-xs uppercase tracking-[0.3em] mb-2 md:mb-3"
          style={{ fontFamily: 'var(--font-display)', color: 'var(--color-primary)', opacity: 0 }}>
          {content.business?.tagline || 'Barbearia de Verdade'}
        </p>

        {/* Subtitle */}
        <p className="hero-subtitle text-xs md:text-sm mb-7 md:mb-9 max-w-xs md:max-w-sm"
          style={{ fontFamily: 'var(--font-body)', color: 'var(--color-text-primary)', lineHeight: 1.8, opacity: 0, textShadow: '0 1px 8px rgba(0,0,0,0.6)' }}>
          {content.hero.subtitle}
        </p>

        {/* CTA */}
        <motion.a
          href={`https://wa.me/${content.business?.whatsapp || '5548988397456'}`}
          target="_blank"
          rel="noopener noreferrer"
          className="hero-cta inline-flex items-center gap-3 px-8 py-3.5 md:px-14 md:py-4 uppercase tracking-[0.1em] md:tracking-[0.15em] text-xs md:text-sm font-semibold whitespace-nowrap"
          style={{
            opacity: 0,
            fontFamily: 'var(--font-display)',
            background: 'var(--color-primary)',
            color: 'var(--color-background)',
            boxShadow: '0 4px 30px rgba(200,164,92,0.25)',
            transition: 'all 0.3s',
          }}
          whileHover={{ scale: 1.04, boxShadow: '0 8px 50px rgba(200,164,92,0.45)' }}
          whileTap={{ scale: 0.97 }}
        >
          <MessageCircle size={18} strokeWidth={2} />
          {t('contact.whatsappCta')}
        </motion.a>
      </div>

      {/* Scroll indicator */}
      <div className="hero-scroll absolute bottom-8 left-1/2 -translate-x-1/2 flex flex-col items-center gap-1.5" style={{ opacity: 0 }}>
        <span className="text-[9px] md:text-[10px] uppercase tracking-[0.2em]"
          style={{ color: 'var(--color-text-muted)', fontFamily: 'var(--font-body)' }}>
          {t('hero.scroll')}
        </span>
        <motion.svg
          width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
          strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"
          style={{ color: 'var(--color-primary)', opacity: 0.5 }}
          animate={{ y: [0, 5, 0] }}
          transition={{ duration: 1.5, repeat: Infinity, ease: 'easeInOut' }}
        >
          <circle cx="12" cy="5" r="3"/>
          <line x1="12" y1="22" x2="12" y2="8"/>
          <path d="M5 12H2a10 10 0 0 0 20 0h-3"/>
        </motion.svg>
      </div>
    </section>
  )
}
