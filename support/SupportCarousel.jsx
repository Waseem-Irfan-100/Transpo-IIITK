import { useCallback, useEffect, useRef, useState } from "react";
import { Swiper, SwiperSlide } from "swiper/react";
import { EffectCoverflow, Autoplay, Pagination, Keyboard, A11y } from "swiper/modules";
import { Phone, Mail, MessageCircle } from "lucide-react";
import "swiper/css";
import "swiper/css/effect-coverflow";
import "swiper/css/pagination";
import "./SupportCarousel.css";

const API = import.meta.env.VITE_API_BASE || "/api";

const initials = (name = "") =>
  name.trim().split(/\s+/).slice(0, 2).map((w) => w[0]?.toUpperCase() || "").join("") || "?";
const telHref = (p = "") => `tel:${p.replace(/[^\d+]/g, "")}`;
const waHref = (p = "") => {
  const d = p.replace(/\D/g, "");
  return `https://wa.me/${d.length === 10 ? "91" + d : d}`;
};

function useReducedMotion() {
  const [reduced, setReduced] = useState(
    () => typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)").matches
  );
  useEffect(() => {
    const mq = window.matchMedia?.("(prefers-reduced-motion: reduce)");
    if (!mq) return;
    const on = (e) => setReduced(e.matches);
    mq.addEventListener("change", on);
    return () => mq.removeEventListener("change", on);
  }, []);
  return reduced;
}

function Avatar({ name, src }) {
  const [broken, setBroken] = useState(false);
  return (
    <div className="sc-photo">
      {src && !broken ? (
        <img src={src} alt={name} loading="lazy" draggable="false" onError={() => setBroken(true)} />
      ) : (
        <span className="sc-photo__fallback" aria-hidden="true">{initials(name)}</span>
      )}
    </div>
  );
}

function ContactCard({ c }) {
  return (
    <article className="sc-card">
      <div className="sc-card__banner" />
      <Avatar name={c.name} src={c.photo_url} />
      <h3 className="sc-card__name">{c.name}</h3>
      {c.role && <p className="sc-card__role">{c.role}</p>}

      <div className="sc-card__rows">
        {c.phone && (
          <a className="sc-row" href={telHref(c.phone)}>
            <Phone size={15} aria-hidden="true" /> <span>{c.phone}</span>
          </a>
        )}
        {c.email && (
          <a className="sc-row" href={`mailto:${c.email}`}>
            <Mail size={15} aria-hidden="true" /> <span>{c.email}</span>
          </a>
        )}
      </div>

      <div className="sc-card__actions">
        {c.phone && (
          <a className="sc-btn sc-btn--primary" href={telHref(c.phone)} aria-label={`Call ${c.name}`}>
            <Phone size={15} /> Call
          </a>
        )}
        {c.phone && c.has_whatsapp !== false && (
          <a className="sc-btn" href={waHref(c.phone)} target="_blank" rel="noopener noreferrer" aria-label={`WhatsApp ${c.name}`}>
            <MessageCircle size={15} /> Chat
          </a>
        )}
        {c.email && (
          <a className="sc-btn" href={`mailto:${c.email}`} aria-label={`Email ${c.name}`}>
            <Mail size={15} /> Mail
          </a>
        )}
      </div>
    </article>
  );
}

/**
 * 3D coverflow carousel of support contacts.
 * - data comes from GET /support/contacts (or pass `contacts` to skip the fetch)
 * - auto-slides, pauses on hover/touch, stops when off-screen or when the user prefers reduced motion
 */
export default function SupportCarousel({ contacts: given, autoplayDelay = 3500 }) {
  const [contacts, setContacts] = useState(given || null);
  const [error, setError] = useState(false);
  const [swiper, setSwiper] = useState(null);
  const wrapRef = useRef(null);
  const reduced = useReducedMotion();

  const load = useCallback(() => {
    setError(false);
    fetch(`${API}/support/contacts`)
      .then((r) => { if (!r.ok) throw new Error(); return r.json(); })
      .then(setContacts)
      .catch(() => setError(true));
  }, []);
  useEffect(() => { if (!given) load(); }, [given, load]);

  // only animate while the carousel is actually visible
  useEffect(() => {
    if (!swiper || !wrapRef.current || reduced || !("IntersectionObserver" in window)) return;
    const io = new IntersectionObserver(
      ([e]) => (e.isIntersecting ? swiper.autoplay?.start() : swiper.autoplay?.stop()),
      { threshold: 0.35 }
    );
    io.observe(wrapRef.current);
    return () => io.disconnect();
  }, [swiper, reduced]);

  if (error)
    return (
      <div className="sc-state">
        <p>Couldn't load support contacts.</p>
        <button className="sc-btn sc-btn--primary" onClick={load}>Try again</button>
      </div>
    );
  if (!contacts)
    return (
      <div className="sc-skeleton" aria-busy="true" aria-label="Loading support contacts">
        <div /><div /><div />
      </div>
    );
  if (contacts.length === 0) return <div className="sc-state"><p>No support contacts added yet.</p></div>;

  const canLoop = contacts.length >= 4;
  return (
    <div className="sc-wrap" ref={wrapRef}>
      <Swiper
        modules={[EffectCoverflow, Autoplay, Pagination, Keyboard, A11y]}
        onSwiper={setSwiper}
        effect="coverflow"
        coverflowEffect={{ rotate: 38, stretch: 6, depth: 170, modifier: 1, scale: 0.94, slideShadows: false }}
        grabCursor
        centeredSlides
        slidesPerView="auto"
        loop={canLoop}
        rewind={!canLoop}
        speed={reduced ? 0 : 750}
        autoplay={reduced ? false : { delay: autoplayDelay, disableOnInteraction: false, pauseOnMouseEnter: true }}
        pagination={{ clickable: true, dynamicBullets: contacts.length > 5 }}
        keyboard={{ enabled: true }}
        a11y={{ prevSlideMessage: "Previous contact", nextSlideMessage: "Next contact" }}
        className="sc-swiper"
      >
        {contacts.map((c) => (
          <SwiperSlide key={c.id ?? c.email ?? c.name} className="sc-slide">
            <ContactCard c={c} />
          </SwiperSlide>
        ))}
      </Swiper>
    </div>
  );
}
