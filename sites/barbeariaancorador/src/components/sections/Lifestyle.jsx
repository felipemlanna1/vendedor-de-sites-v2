import { useRef, useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

gsap.registerPlugin(ScrollTrigger)

/**
 * Lifestyle — Cultura & Estilo (Horizontal Scroll Showstopper)
 *
 * 3 chapters with fullscreen photos, circular clip-path reveals,
 * content wipe-in, and progress bar. Adapted from v2's S3Ritual
 * but using Lifestyle content (Ritual, Tradição, Conexão).
 */

const CHAPTERS = [
  { image: '/images/navalha-ritual.jpg', alt: 'Ritual da navalha na barbearia clássica', position: 'center' },
  { image: '/images/sucata-tradicao.jpg', alt: 'Sucata barbeiro clássico com cliente', position: 'center top' },
  { image: '/images/conexao-genuina.webp', alt: 'Conexão genuína na Barbearia Ancorador', position: '35% center' },
]

export default function Lifestyle() {
  const { t } = useTranslation()
  const sectionRef = useRef(null)
  const trackRef = useRef(null)
  const progressRef = useRef(null)
  const [activeChapter, setActiveChapter] = useState(0)

  const blocks = [
    { label: t('lifestyle.block1Label'), title: t('lifestyle.block1Title'), desc: t('lifestyle.block1Desc') },
    { label: t('lifestyle.block2Label'), title: t('lifestyle.block2Title'), desc: t('lifestyle.block2Desc') },
    { label: t('lifestyle.block3Label'), title: t('lifestyle.block3Title'), desc: t('lifestyle.block3Desc') },
  ]

  useEffect(() => {
    const section = sectionRef.current
    const track = trackRef.current
    const progress = progressRef.current
    if (!section || !track) return

    const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) ||
      (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)
    if (prefersReduced || isIOS) return

    track.style.width = `${blocks.length * 100}vw`

    const chapters = track.querySelectorAll('.lifestyle-chapter')
    const totalChapters = chapters.length

    const ctx = gsap.context(() => {
      // Main horizontal scroll pin + scrub
      const scrollTween = gsap.to(track, {
        x: () => -(track.scrollWidth - window.innerWidth),
        ease: 'none',
        scrollTrigger: {
          trigger: section,
          pin: true,
          scrub: 1,
          end: () => `+=${track.scrollWidth - window.innerWidth}`,
          invalidateOnRefresh: true,
          pinType: 'fixed',
          onUpdate: (self) => {
            if (progress) {
              progress.style.width = `${self.progress * 100}%`
            }
            const chapter = Math.floor(self.progress * totalChapters)
            setActiveChapter(Math.min(chapter, totalChapters - 1))
          },
        },
      })

      // Circular clip-path reveals for each chapter's photo
      chapters.forEach((chapter, i) => {
        if (i === 0) return
        const photo = chapter.querySelector('.lifestyle-photo')
        if (!photo) return

        gsap.fromTo(
          photo,
          { clipPath: 'circle(0% at 50% 50%)' },
          {
            clipPath: 'circle(75% at 50% 50%)',
            duration: 0.8,
            ease: 'power2.out',
            scrollTrigger: {
              trigger: chapter,
              containerAnimation: scrollTween,
              start: 'left 80%',
              end: 'left 30%',
              scrub: 1,
            },
          }
        )
      })

      // Content reveal for each chapter
      chapters.forEach((chapter) => {
        const contentEl = chapter.querySelector('.lifestyle-content')
        if (!contentEl) return

        gsap.fromTo(
          contentEl,
          { clipPath: 'inset(0 100% 0 0)', x: 40 },
          {
            clipPath: 'inset(0 0% 0 0)',
            x: 0,
            ease: 'power3.out',
            scrollTrigger: {
              trigger: chapter,
              containerAnimation: scrollTween,
              start: 'left 70%',
              end: 'left 40%',
              scrub: 1,
            },
          }
        )
      })

      // Decorative line draw for each chapter
      chapters.forEach((chapter) => {
        const line = chapter.querySelector('.chapter-line')
        if (!line) return

        gsap.fromTo(
          line,
          { scaleX: 0 },
          {
            scaleX: 1,
            scrollTrigger: {
              trigger: chapter,
              containerAnimation: scrollTween,
              start: 'left 55%',
              end: 'left 30%',
              scrub: 1,
            },
          }
        )
      })
    }, section)

    return () => ctx.revert()
  }, [])

  const bgColors = ['#0A0A0A', '#0C0B09', '#0E0D0B']

  return (
    <section
      id="lifestyle"
      ref={sectionRef}
      className="relative"
      style={{
        background: bgColors[activeChapter] || 'var(--color-background)',
        transition: 'background 0.6s ease',
      }}
    >
      {/* Overflow wrapper */}
      <div style={{ overflow: 'hidden', width: '100%', maxWidth: '100vw' }}>
        <div
          ref={trackRef}
          className="lifestyle-track flex h-screen will-change-transform"
          style={{ width: '100vw' }}
        >
          {blocks.map((block, i) => {
            const isFirst = i === 0

            return (
              <div
                key={i}
                className="lifestyle-chapter relative h-full shrink-0"
                style={{ width: '100vw' }}
              >
                {/* Background photo */}
                <div
                  className="lifestyle-photo absolute inset-0"
                  role="img"
                  aria-label={CHAPTERS[i].alt}
                  style={{
                    backgroundImage: `url(${CHAPTERS[i].image})`,
                    backgroundSize: 'cover',
                    backgroundPosition: CHAPTERS[i].position || 'center',
                    ...(isFirst ? {} : { clipPath: 'circle(0% at 50% 50%)' }),
                  }}
                />

                {/* Gradient overlay — darker right for text */}
                <div
                  className="absolute inset-0 hidden md:block"
                  style={{
                    background: 'linear-gradient(to right, rgba(10,10,10,0.15) 0%, rgba(10,10,10,0.7) 35%, rgba(10,10,10,0.9) 55%, rgba(10,10,10,0.95) 100%)',
                  }}
                />

                {/* Mobile gradient — bottom-heavy */}
                <div
                  className="absolute inset-0 md:hidden"
                  style={{
                    background: 'linear-gradient(to bottom, rgba(10,10,10,0.1) 0%, rgba(10,10,10,0.8) 45%, rgba(10,10,10,0.95) 100%)',
                  }}
                />

                {/* Content overlay */}
                <div className="lifestyle-content relative z-[3] h-full flex flex-col justify-end pb-24 px-8 md:justify-center md:pb-0 md:items-end">
                  <div className="md:w-[45%] md:pr-12 lg:pr-20">
                    {/* Label */}
                    <span
                      className="block text-xs uppercase tracking-[0.3em] mb-4"
                      style={{ color: 'var(--color-primary)', fontFamily: 'var(--font-display)' }}
                    >
                      {block.label}
                    </span>

                    {/* Title */}
                    <h3
                      className="uppercase tracking-[0.1em] leading-[0.95] mb-6"
                      style={{
                        color: 'var(--color-text-primary)',
                        fontFamily: 'var(--font-display)',
                        fontSize: 'clamp(2rem, 5vw, 4rem)',
                      }}
                    >
                      {block.title}
                    </h3>

                    {/* Decorative line */}
                    <div
                      className="chapter-line w-16 h-[2px] mb-6 origin-left"
                      style={{ background: 'var(--color-primary)', opacity: 0.6, transform: 'scaleX(0)' }}
                    />

                    {/* Description */}
                    <p
                      className="text-base md:text-lg leading-relaxed max-w-[440px]"
                      style={{
                        fontFamily: 'var(--font-body)',
                        color: 'var(--color-text-secondary)',
                        lineHeight: 1.8,
                      }}
                    >
                      {block.desc}
                    </p>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Section label — top center */}
      <p
        className="absolute top-6 left-1/2 -translate-x-1/2 z-[10] text-center tracking-[0.3em] uppercase text-xs"
        style={{ color: 'var(--color-primary)', opacity: 0.6, fontFamily: 'var(--font-display)' }}
      >
        {t('lifestyle.sectionTitle')}
      </p>

      {/* Progress line at bottom */}
      <div
        className="absolute bottom-0 left-0 right-0 z-[10]"
        style={{ height: '2px', background: 'rgba(200,164,92,0.15)' }}
      >
        <div
          ref={progressRef}
          style={{
            height: '100%',
            width: '0%',
            background: 'var(--color-primary)',
            transition: 'width 0.05s linear',
          }}
        />
      </div>

      {/* Chapter indicator */}
      <div className="absolute bottom-6 right-8 z-[10] flex items-center gap-2">
        <span
          className="tracking-[0.15em] uppercase text-sm"
          style={{ color: 'var(--color-text-muted)', fontFamily: 'var(--font-display)' }}
        >
          {t('lifestyle.sectionTitle')}
        </span>
        <span
          className="font-bold text-lg"
          style={{ color: 'var(--color-primary)', fontFamily: 'var(--font-display)' }}
        >
          {String(activeChapter + 1).padStart(2, '0')}/{String(blocks.length).padStart(2, '0')}
        </span>
      </div>
    </section>
  )
}
