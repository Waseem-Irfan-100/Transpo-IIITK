import { useCallback, useEffect, useRef, useState } from "react";
import { Swiper, SwiperSlide } from "swiper/react";
import { EffectCoverflow, Autoplay, Pagination, Keyboard, A11y } from "swiper/modules";
import { Phone, Mail, MessageCircle, ChevronLeft, ChevronRight, X } from "lucide-react";
import "swiper/css";
import "swiper/css/effect-coverflow";
import "swiper/css/pagination";
import "./SupportCarousel.css";
import { useBackClose } from "../navHistory";

const API = import.meta.env.VITE_API_BASE || "/api";

const initials = (name = "") =>
  name.trim().split(/\s+/).slice(0, 2).map((w) => w[0]?.toUpperCase() || "").join("") || "?";

/** "8838150991" | "+91 883 815 0991" -> "8838150991" (10-digit national number) */
const national = (p = "") => {
  const d = p.replace(/\D/g, "");
  return d.length === 12 && d.startsWith("91") ? d.slice(2) : d;
};
/** -> "+91 88381 50991" */
const prettyPhone = (p = "") => {
  const d = national(p);
  return d.length === 10 ? `+91 ${d.slice(0, 5)} ${d.slice(5)}` : p;
};
const telHref = (p = "") => `tel:+91${national(p)}`;
const waHref = (p = "") => `https://wa.me/91${national(p)}`;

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
    <div className="sc-ring">
      <svg className="sc-ring__svg" viewBox="0 0 132 132" aria-hidden="true">
        <circle className="sc-ring__track" cx="66" cy="66" r="63" />
        <circle className="sc-ring__bar" cx="66" cy="66" r="63" pathLength="100" />
      </svg>
      <div className="sc-avatar">
        {src && !broken ? (
          <img src={src} alt={name} loading="lazy" draggable="false" onError={() => setBroken(true)} />
        ) : (
          <span className="sc-avatar__fallback" aria-hidden="true">{initials(name)}</span>
        )}
      </div>
    </div>
  );
}

function ContactCard({ c, onPhone }) {
  return (
    <div className="sc-item">
      <article className="sc-card">
        <Avatar name={c.name} src={c.photo_url} />
        <h3 className="sc-card__name">{c.name}</h3>
        {c.role && <p className="sc-card__role">{c.role}</p>}
      </article>

      <div className="sc-links">
        {c.phone && (
          <button type="button" className="sc-link sc-link--phone" onClick={() => onPhone(c)}
            aria-label={`Contact ${c.name} at ${prettyPhone(c.phone)}`}>
            <Phone size={15} aria-hidden="true" />
            <span>{prettyPhone(c.phone)}</span>
          </button>
        )}
        {c.email && (
          <a className="sc-link sc-link--mail" href={`mailto:${c.email.toLowerCase()}`}
            aria-label={`Email ${c.name}`}>
            <Mail size={15} aria-hidden="true" />
            <span>{c.email.toLowerCase()}</span>
          </a>
        )}
      </div>
    </div>
  );
}

/** Call / WhatsApp chooser, shown over the stage when a number is tapped */
function PhonePicker({ c, onClose }) {
  useBackClose(true, onClose);
  useEffect(() => {
    const onKey = (e) => { if (e.key === "Escape") { e.stopPropagation(); onClose(); } };
    document.addEventListener("keydown", onKey, true);
    return () => document.removeEventListener("keydown", onKey, true);
  }, [onClose]);

  return (
    <div className="sc-picker" onClick={onClose}>
      <div className="sc-picker__panel" role="dialog" aria-label={`Contact ${c.name}`} onClick={(e) => e.stopPropagation()}>
        <div className="sc-picker__head">
          <div>
            <p className="sc-picker__name">{c.name}</p>
            <p className="sc-picker__num">{prettyPhone(c.phone)}</p>
          </div>
          <button type="button" className="sc-picker__x" onClick={onClose} aria-label="Close"><X size={16} /></button>
        </div>
        <div className="sc-picker__opts">
          <a className="sc-opt sc-opt--call" href={telHref(c.phone)} onClick={onClose}>
            <span className="sc-opt__ico"><Phone size={18} /></span>
            Call
          </a>
          {c.has_whatsapp !== false && (
            <a className="sc-opt sc-opt--wa" href={waHref(c.phone)} target="_blank" rel="noopener noreferrer" onClick={onClose}>
              <span className="sc-opt__ico"><MessageCircle size={18} /></span>
              WhatsApp
            </a>
          )}
        </div>
      </div>
    </div>
  );
}

/** feed each slide its distance from centre (0 = active) so CSS can blur/darken smoothly while dragging */
function paintDepth(swiper) {
  swiper.slides.forEach((s) => {
    s.style.setProperty("--d", Math.min(Math.abs(s.progress), 2).toFixed(3));
  });
}
function syncDuration(swiper, ms) {
  swiper.slides.forEach((s) => { s.style.setProperty("--t", `${ms}ms`); });
}

/**
 * 3D coverflow carousel of support contacts.
 * - data comes from GET /support/contacts (or pass `contacts` to skip the fetch)
 * - auto-slides, pauses on hover/touch, stops when off-screen or when the user prefers reduced motion
 */
export default function SupportCarousel({ contacts: given, autoplayDelay = 3800 }) {
  const [contacts, setContacts] = useState(given || null);
  const [error, setError] = useState(false);
  const [swiper, setSwiper] = useState(null);
  const [picker, setPicker] = useState(null);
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

  // only animate while visible
  useEffect(() => {
    if (!swiper || !wrapRef.current || reduced || !("IntersectionObserver" in window)) return;
    const io = new IntersectionObserver(
      ([e]) => (e.isIntersecting && !picker ? swiper.autoplay?.start() : swiper.autoplay?.stop()),
      { threshold: 0.35 }
    );
    io.observe(wrapRef.current);
    return () => io.disconnect();
  }, [swiper, reduced, picker]);

  // pause while the call/whatsapp chooser is open
  useEffect(() => {
    if (!swiper || reduced) return;
    picker ? swiper.autoplay?.stop() : swiper.autoplay?.start();
  }, [picker, swiper, reduced]);

  const closePicker = useCallback(() => setPicker(null), []);

  if (error)
    return (
      <div className="sc-stage sc-stage--state">
        <p>Couldn't load support contacts.</p>
        <button className="sc-retry" onClick={load}>Try again</button>
      </div>
    );
  if (!contacts)
    return (
      <div className="sc-stage sc-skeleton" aria-busy="true" aria-label="Loading support contacts">
        <div /><div /><div />
      </div>
    );
  if (contacts.length === 0)
    return <div className="sc-stage sc-stage--state"><p>No support contacts added yet.</p></div>;

  const canLoop = contacts.length >= 5;
  return (
    <div className={`sc-stage${reduced ? " sc-stage--static" : ""}`} ref={wrapRef}>
      <Swiper
        modules={[EffectCoverflow, Autoplay, Pagination, Keyboard, A11y]}
        onSwiper={setSwiper}
        effect="coverflow"
        coverflowEffect={{ rotate: 30, stretch: 0, depth: 180, modifier: 1, scale: 0.9, slideShadows: false }}
        grabCursor
        centeredSlides
        slideToClickedSlide
        watchSlidesProgress
        slidesPerView="auto"
        loop={canLoop}
        rewind={!canLoop}
        speed={reduced ? 0 : 850}
        resistanceRatio={0.6}
        autoplay={reduced ? false : { delay: autoplayDelay, disableOnInteraction: false, pauseOnMouseEnter: true }}
        pagination={{ clickable: true, dynamicBullets: contacts.length > 6 }}
        keyboard={{ enabled: true }}
        a11y={{ prevSlideMessage: "Previous contact", nextSlideMessage: "Next contact" }}
        onProgress={paintDepth}
        onSetTranslate={paintDepth}
        onSetTransition={syncDuration}
        onAfterInit={paintDepth}
        onAutoplayTimeLeft={(_, __, progress) => {
          wrapRef.current?.style.setProperty("--ap", Math.min(Math.max(1 - progress, 0), 1).toFixed(4));
        }}
        className="sc-swiper"
      >
        {contacts.map((c) => (
          <SwiperSlide key={c.id ?? c.email ?? c.name} className="sc-slide">
            <ContactCard c={c} onPhone={setPicker} />
          </SwiperSlide>
        ))}
      </Swiper>

      <button type="button" className="sc-nav sc-nav--prev" onClick={() => swiper?.slidePrev()} aria-label="Previous contact">
        <ChevronLeft size={20} />
      </button>
      <button type="button" className="sc-nav sc-nav--next" onClick={() => swiper?.slideNext()} aria-label="Next contact">
        <ChevronRight size={20} />
      </button>

      {picker && <PhonePicker c={picker} onClose={closePicker} />}
    </div>
  );
}
