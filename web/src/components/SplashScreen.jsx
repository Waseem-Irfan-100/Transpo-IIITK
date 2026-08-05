import { useEffect, useState } from "react";
import "./SplashScreen.css";

const TOTAL_MS = 3000;

export default function SplashScreen({ onDone }) {
  const [leaving, setLeaving] = useState(false);

  useEffect(() => {
    const leaveAt = setTimeout(() => setLeaving(true), TOTAL_MS - 650);
    const doneAt = setTimeout(() => onDone?.(), TOTAL_MS);
    return () => {
      clearTimeout(leaveAt);
      clearTimeout(doneAt);
    };
  }, [onDone]);

  return (
    <div
      className={`splash ${leaving ? "splash--leave" : ""}`}
      onClick={() => onDone?.()}
      role="button"
      aria-label="Skip intro"
    >
      <div className="splash__road" />

      <img src="/transpo-logo.png" alt="Transpo" className="splash__logo" />

      <div className="splash__wordmark">
        <span className="splash__word">TRANSPO</span>
        <span className="splash__tagline">IIIT Kottayam · campus transit</span>
      </div>

      <div className="splash__initiative">
        <div className="splash__logos-wrap">
          <img src="/trendles_logo.png" alt="Trendles" className="splash__logo-trendles" />
          <span className="splash__logo-sep">✕</span>
          <img src="/iiitk_logo.png" alt="IIIT Kottayam" className="splash__logo-iiitk" />
        </div>
        <span className="splash__trendles-text">A Trendles Initiative</span>
      </div>

      <div className="splash__flap-hint">
        <span />
        <span />
        <span />
      </div>
    </div>
  );
}
