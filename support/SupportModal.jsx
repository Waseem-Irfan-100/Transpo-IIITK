import { useEffect } from "react";
import { createPortal } from "react-dom";
import SupportCarousel from "./SupportCarousel";

export default function SupportModal({ onClose }) {
  useEffect(() => {
    const onKey = (e) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", onKey);
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => { document.removeEventListener("keydown", onKey); document.body.style.overflow = prev; };
  }, [onClose]);

  return createPortal(
    <div className="sc-overlay" onClick={onClose}>
      <div className="sc-sheet" role="dialog" aria-modal="true" aria-label="Support contacts" onClick={(e) => e.stopPropagation()}>
        <div className="sc-sheet__head">
          <h2 className="sc-sheet__title">Need help?</h2>
          <button className="sc-sheet__close" onClick={onClose} aria-label="Close">✕</button>
        </div>
        <p className="sc-sheet__sub">Swipe to meet the team. Tap a number or email to reach them.</p>
        <SupportCarousel />
      </div>
    </div>,
    document.body
  );
}
