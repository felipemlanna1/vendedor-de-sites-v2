const SITE = 'https://barbeariaancorador.com.br'
const IMG = `${SITE}/images/logo-profile-hd.jpg`

export default function JsonLd({ content }) {
  const business = {
    "@context": "https://schema.org",
    "@type": ["BarberShop", "LocalBusiness", "HealthAndBeautyBusiness"],
    "@id": `${SITE}/#business`,
    "name": content.business.name,
    "alternateName": ["Ancorador Barbearia", "Ancorador", "Barbearia Ancorador Lagoa"],
    "description": "Melhor barbearia da Lagoa da Conceição, Florianópolis. Cortes clássicos, barba com navalha quente, limpeza de pele e design de sobrancelhas. Atendimento premium na Ilha da Magia.",
    "slogan": "Barbearia de Verdade",
    "image": [IMG],
    "logo": IMG,
    "telephone": "+5548988397456",
    "email": content.business.email,
    "url": SITE,
    "hasMap": "https://www.google.com/maps/search/?api=1&query=Barbearia+Ancorador+Lagoa+da+Concei%C3%A7%C3%A3o",
    "address": {
      "@type": "PostalAddress",
      "streetAddress": content.business.address,
      "addressLocality": "Florianópolis",
      "addressRegion": "SC",
      "postalCode": content.business.cep || "88062-000",
      "addressCountry": "BR"
    },
    "areaServed": [
      { "@type": "City", "name": "Florianópolis", "@id": "https://www.wikidata.org/wiki/Q25444" },
      { "@type": "Place", "name": "Lagoa da Conceição, Florianópolis" },
      { "@type": "Place", "name": "Barra da Lagoa, Florianópolis" },
      { "@type": "Place", "name": "Rio Tavares, Florianópolis" },
      { "@type": "Place", "name": "Campeche, Florianópolis" },
      { "@type": "Place", "name": "Córrego Grande, Florianópolis" },
      { "@type": "Place", "name": "Carianos, Florianópolis" },
      { "@type": "Place", "name": "Joaquina, Florianópolis" },
      { "@type": "Place", "name": "Canto da Lagoa, Florianópolis" }
    ],
    "geo": {
      "@type": "GeoCoordinates",
      "latitude": -27.5969,
      "longitude": -48.4536
    },
    "openingHoursSpecification": [
      {
        "@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
        "opens": "09:00",
        "closes": "19:00"
      }
    ],
    "paymentAccepted": ["Cash", "Credit Card", "Debit Card", "PIX"],
    "currenciesAccepted": "BRL",
    "priceRange": "$$",
    "sameAs": [
      "https://www.instagram.com/barbeariaancorador/",
      "https://www.instagram.com/sucatabarber/"
    ],
    "founder": {
      "@type": "Person",
      "name": "Bruno 'Sucata'",
      "jobTitle": "Barbeiro & Fundador",
      "sameAs": "https://www.instagram.com/sucatabarber/"
    },
    "foundingDate": "2024",
    "employee": [
      {
        "@type": "Person",
        "name": "Bruno 'Sucata'",
        "jobTitle": "Barbeiro Mestre",
        "sameAs": "https://www.instagram.com/sucatabarber/"
      }
    ],
    "makesOffer": (content.services?.items || []).map(s => ({
      "@type": "Offer",
      "priceCurrency": "BRL",
      "price": s.price,
      "availability": "https://schema.org/InStock",
      "itemOffered": {
        "@type": "Service",
        "name": s.name,
        "description": s.description,
        "provider": { "@id": `${SITE}/#business` },
        "areaServed": "Lagoa da Conceição, Florianópolis"
      }
    })),
    "hasOfferCatalog": {
      "@type": "OfferCatalog",
      "name": "Serviços de Barbearia",
      "itemListElement": (content.services?.items || []).map(s => ({
        "@type": "Offer",
        "itemOffered": { "@type": "Service", "name": s.name, "description": s.description },
        "price": s.price,
        "priceCurrency": "BRL"
      }))
    },
    "knowsAbout": [
      "Corte clássico masculino",
      "Barba com navalha quente",
      "Barbearia clássica",
      "Limpeza de pele masculina",
      "Design de sobrancelhas masculinas",
      "Produtos Caballeros",
      "Produtos GOAT"
    ],
    "keywords": "barbearia lagoa da conceição, barbearia florianópolis, barba navalha, corte clássico, barbeiro floripa"
  }

  const website = {
    "@context": "https://schema.org",
    "@type": "WebSite",
    "@id": `${SITE}/#website`,
    "url": SITE,
    "name": "Barbearia Ancorador",
    "inLanguage": "pt-BR",
    "publisher": { "@id": `${SITE}/#business` }
  }

  const breadcrumb = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
      { "@type": "ListItem", "position": 1, "name": "Início", "item": SITE },
      { "@type": "ListItem", "position": 2, "name": "Barbearia Lagoa da Conceição" }
    ]
  }

  const faq = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
      {
        "@type": "Question",
        "name": "Qual a melhor barbearia da Lagoa da Conceição?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "A Barbearia Ancorador é referência em cortes clássicos e barba com navalha na Lagoa da Conceição, Florianópolis. Fundada por Bruno 'Sucata' em 2024, oferece atendimento premium com tradição de barbearia de verdade."
        }
      },
      {
        "@type": "Question",
        "name": "Onde fica a Barbearia Ancorador?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Av. Afonso Delambert Neto, 540 — Lagoa da Conceição, Florianópolis/SC, CEP 88062-000."
        }
      },
      {
        "@type": "Question",
        "name": "Quais os serviços da Barbearia Ancorador?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Corte clássico masculino, barba com navalha quente, design de sobrancelhas, limpeza de pele e combo corte + barba. Valores atualizados no site ou pelo WhatsApp (48) 98839-7456."
        }
      },
      {
        "@type": "Question",
        "name": "Qual o horário de funcionamento?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "Segunda a Sábado, das 09h às 19h."
        }
      },
      {
        "@type": "Question",
        "name": "Como agendar um horário?",
        "acceptedAnswer": {
          "@type": "Answer",
          "text": "O agendamento pode ser feito pelo WhatsApp (48) 98839-7456 ou pelo Instagram @barbeariaancorador."
        }
      }
    ]
  }

  const graph = { "@context": "https://schema.org", "@graph": [business, website, breadcrumb, faq] }

  return (
    <script
      type="application/ld+json"
      dangerouslySetInnerHTML={{ __html: JSON.stringify(graph) }}
    />
  )
}
