import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { DotLottieReact } from '@lottiefiles/dotlottie-react';
import { DotLottie } from '@lottiefiles/dotlottie-web';
import { User, HelpCircle, LogOut, Moon, Sun, Clock, AlertTriangle, ChevronDown, CornerUpLeft, Search, CalendarDays, ArrowUpDown, History } from "lucide-react";
import { AutoSection, CabSection } from "./AutoCabSection";
import { CommunitySection } from "./CommunitySection";
import AuthModal from "./AuthModal";
import { subscribeUserToPush } from "../pushService";
import TermsModal from "./TermsModal";
import { ProfileSection } from "./Profile";
import ReactAnimatedWeather from 'react-animated-weather';
import "./Dashboard.css";
import SupportModal from "./SupportModal";
import { onBack, pushEntry, replaceEntry, useBackClose } from "../navHistory";

const AnimatedWeather = ReactAnimatedWeather.default ? ReactAnimatedWeather.default : ReactAnimatedWeather;

function ThemeToggle({ isDark, onToggle }) {
  return (
    <button
      onClick={onToggle}
      title={isDark ? "Switch to Light Mode" : "Switch to Dark Mode"}
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        width: '32px',
        height: '32px',
        marginRight: '12px',
        borderRadius: '50%',
        background: isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.05)',
        border: 'none',
        cursor: 'pointer',
        color: 'var(--text-primary)',
        transition: 'all 0.4s cubic-bezier(0.4, 0, 0.2, 1)',
        transform: isDark ? 'rotate(-360deg)' : 'rotate(0deg)'
      }}
      aria-label="Toggle theme"
    >
      {isDark ? <Moon size={16} strokeWidth={2.5} /> : <Sun size={16} strokeWidth={2.5} />}
    </button>
  );
}

// ── Dark Mode Hook ────────────────────────────────────────────────
function useDarkMode() {
  const [isDark, setIsDark] = useState(() => {
    try {
      const saved = localStorage.getItem("transpo-theme");
      if (saved) return saved === "dark";
      // Force light theme by default on first visit
      return false;
    } catch {
      return false;
    }
  });

  useEffect(() => {
    const root = document.documentElement;
    if (isDark) {
      root.setAttribute("data-theme", "dark");
    } else {
      root.removeAttribute("data-theme");
    }
    try {
      localStorage.setItem("transpo-theme", isDark ? "dark" : "light");
    } catch { /* ignore */ }
  }, [isDark]);

  const toggle = useCallback(() => setIsDark((v) => !v), []);
  return { isDark, toggle };
}

const API_BASE = import.meta.env.VITE_API_BASE || "/api";

const pad2 = (n) => String(n).padStart(2, "0");

function addMinutes(date, mins) {
  return new Date(date.getTime() + mins * 60000);
}

function formatTime(date) {
  return `${pad2(date.getHours())}:${pad2(date.getMinutes())}`;
}

function formatClock(date) {
  return `${pad2(date.getHours())}:${pad2(date.getMinutes())}:${pad2(date.getSeconds())}`;
}

function formatCountdown(msLeft) {
  if (msLeft < -60000) {
    const minsAgo = Math.floor(Math.abs(msLeft) / 60000);
    return `${minsAgo}m ago`;
  }
  if (msLeft <= 0) return "DUE NOW";
  const totalSecs = Math.floor(msLeft / 1000);
  const mins = Math.floor(totalSecs / 60);
  const secs = totalSecs % 60;
  if (mins >= 60) {
    const hrs = Math.floor(mins / 60);
    const rm = mins % 60;
    return `in ${hrs}h ${pad2(rm)}m`;
  }
  return `in ${mins}m ${pad2(secs)}s`;
}

function getBusIcon(bus) {
  if (bus.type === "private") return "/private_bus_icon.png";
  if (bus.busClass === "LS") return "/ksrtc_ls.png";
  if (bus.busClass === "FP") return "/ksrtc_fp.png";
  if (bus.busClass === "SF" || bus.busClass === "SP") return "/ksrtc_sp.png";
  return "/ksrtc_ls.png";
}

function formatUserName(user) {
  if (user.full_name && user.full_name !== "Student Contributor") {
    return user.full_name.split(' ')[0];
  }
  if (user.username) return user.username;
  return "Contributor";
}

function TypewriterText({ text, speed = 30, delay = 0 }) {
  const [displayed, setDisplayed] = useState("");
  useEffect(() => {
    let i = 0;
    setDisplayed("");
    if (!text) return;

    let timer;
    const startTimeout = setTimeout(() => {
      timer = setInterval(() => {
        i++;
        setDisplayed(text.slice(0, i));
        if (i >= text.length) clearInterval(timer);
      }, speed);
    }, delay);

    return () => {
      clearTimeout(startTimeout);
      if (timer) clearInterval(timer);
    };
  }, [text, speed, delay]);
  return <>{displayed}</>;
}

function AnimatedWarningBanner({ icon, prefix, text, className, onClose, overrideStyle }) {
  const [stage, setStage] = useState("typing");

  useEffect(() => {
    const t1 = setTimeout(() => setStage("vanishing"), 20000);
    const t2 = setTimeout(() => setStage("gone"), 21000);
    return () => { clearTimeout(t1); clearTimeout(t2); };
  }, []);

  if (stage === "gone") return null;

  const vanishStyle = stage === "vanishing" ? {
    margin: 0,
    marginTop: 0,
    marginBottom: 0,
    padding: 0,
    paddingTop: 0,
    paddingBottom: 0,
    maxHeight: 0,
    opacity: 0,
    borderWidth: 0,
    transform: "translateY(-10px) scale(0.98)",
  } : {
    maxHeight: "300px",
    opacity: 1,
    transform: "translateY(0) scale(1)",
  };

  return (
    <div
      className={className}
      style={{
        padding: "10px 14px",
        ...overrideStyle,
        ...vanishStyle,
        transition: "all 0.8s cubic-bezier(0.4, 0, 0.2, 1)",
        overflow: "hidden",
        boxSizing: "border-box"
      }}
      role="alert"
    >
      <div style={{ display: "flex", alignItems: "center", gap: "10px", width: "100%" }}>
        {icon}
        <span style={{ flex: 1 }}>
          {prefix && <strong>{prefix} </strong>}
          <TypewriterText text={text} speed={30} />
        </span>
        {onClose && <button onClick={onClose} style={{ background: "none", border: "none", color: "inherit", cursor: "pointer", fontSize: "16px", marginLeft: "auto" }}>✕</button>}
      </div>
    </div>
  );
}

function ProfileDropdown({ user, isDark, toggleDark, onLogout, onClose, onProfileClick, onSupportClick, onTermsClick }) {
  const [activeTheme, setActiveTheme] = useState(isDark ? 'dark' : 'light');

  return (
    <div className="untitled-dropdown-menu">
      <div className="untitled-dropdown-header">
        <p className="untitled-dropdown-title">{user?.is_admin ? "Admin Account" : "Campus Account"}</p>
        <p className="untitled-dropdown-subtitle" style={{ whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", width: "100%" }}>{user?.college_mail_id || user?.email}</p>
      </div>

      <div className="untitled-dropdown-section">
        <button className="untitled-dropdown-item" onClick={(e) => { e.stopPropagation(); onProfileClick(e); }}>
          <User size={16} className="untitled-dropdown-icon" /> View profile <span className="untitled-addon">⌘K→P</span>
        </button>
      </div>

      <div className="untitled-dropdown-section">
        <button className="untitled-dropdown-item" onClick={(e) => { e.stopPropagation(); onSupportClick && onSupportClick(e); }}>
          <HelpCircle size={16} className="untitled-dropdown-icon" /> Support
        </button>
      </div>



      <div className="untitled-dropdown-section">
        <button className="untitled-dropdown-item" onClick={(e) => { e.stopPropagation(); onClose(); onLogout(e); }}>
          <LogOut size={16} className="untitled-dropdown-icon" /> Sign out
        </button>
      </div>

      <div className="untitled-dropdown-footer">
        <span onClick={(e) => { e.stopPropagation(); onClose(); onTermsClick && onTermsClick(e); }} style={{cursor: "pointer", textDecoration: "underline"}}>Terms & Conditions</span>
        <span>v2.0.1</span>
      </div>
    </div>
  );
}

function getTicketPriceInfo(bus) {
  // Fares come from the backend (/fares table). Nothing is calculated here.
  return {
    price: bus.fare !== null && bus.fare !== undefined ? `₹${bus.fare}` : "Check fare",
    note: bus.freeForWomen ? "Free for Women" : null,
  };
}

// Local "YYYY-MM-DD" (toISOString gives the UTC date, which is a day behind before 05:30 IST).
function toDateStr(date) {
  return `${date.getFullYear()}-${pad2(date.getMonth() + 1)}-${pad2(date.getDate())}`;
}

function formatTravelDate(dateStr) {
  return new Date(`${dateStr}T00:00`).toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short" });
}

// Maps one /trips/search result onto the card model. The server already decided WHICH buses run
// from -> to and WHEN; this only converts "HH:MM" into a countdown (wrapping past midnight to tomorrow).
// With a travelDate (a future "YYYY-MM-DD") the bus is placed on that day as a planned time instead.
function toCard(bus, now, travelDate) {
  const [h, m] = bus.departs.split(":").map(Number);
  const depAt = travelDate ? new Date(`${travelDate}T00:00`) : new Date(now);
  depAt.setHours(h, m, 0, 0);
  const isNextDay = !travelDate && depAt.getTime() < now.getTime() - (5 * 60000); // 5 min retention after scheduled departure
  if (isNextDay) depAt.setDate(depAt.getDate() + 1);
  const isSecondSaturday = depAt.getDay() === 6 && depAt.getDate() >= 8 && depAt.getDate() <= 14;
  const isNoServiceDay = depAt.getDay() === 0 || isSecondSaturday;
  const isPrivate = bus.bus_class === "Private";
  return {
    _key: bus.trip_id,
    tripId: bus.trip_id,
    time: bus.departs,
    operator: bus.operator,
    type: isPrivate ? "private" : "ksrtc",
    busClass: isPrivate ? null : bus.bus_class,
    destination: bus.to_stop,
    note: `towards ${bus.towards}`,
    fare: bus.fare,
    freeForWomen: bus.free_for_women,
    depAt,
    msLeft: depAt.getTime() - now.getTime(),
    isNextDay,
    plannedFor: travelDate || null,
    twinCityNotice: bus.nearby ? `Near by: ${bus.to_stop}` : null,
    isWeekendNoService: Boolean(!bus.runs_weekends && isNoServiceDay),
    searchDest: bus.to_stop,
    searchETA: bus.arrives,
    originConfirmed: bus.origin_confirmed,
  };
}

function statusFor(msLeft) {
  const min = msLeft / 60000;
  if (min < -5) return { label: "Passed", tone: "passed", emoji: "⬛" };
  if (min <= 5) return { label: "Due Now!", tone: "duenow", emoji: "🟠" };
  return { label: "Scheduled", tone: "idle", emoji: "🕐" };
}

function getTodayDateStr() {
  return new Date().toISOString().split("T")[0];
}

function canSubmitCorrection(tripKey) {
  try {
    const key = `transpo_corrections_${getTodayDateStr()}`;
    const data = JSON.parse(localStorage.getItem(key)) || { count: 0, trips: [] };
    if (data.trips.includes(tripKey)) {
      return { allowed: false, reason: "You have already submitted a timing correction for this specific bus trip today." };
    }
    if (data.count >= 4) {
      return { allowed: false, reason: "Daily limit reached! You can submit a maximum of 4 corrections per day." };
    }
    return { allowed: true };
  } catch {
    return { allowed: true };
  }
}

function recordCorrection(tripKey) {
  try {
    const key = `transpo_corrections_${getTodayDateStr()}`;
    const data = JSON.parse(localStorage.getItem(key)) || { count: 0, trips: [] };
    data.count = (data.count || 0) + 1;
    if (!data.trips.includes(tripKey)) data.trips.push(tripKey);
    localStorage.setItem(key, JSON.stringify(data));
  } catch {
    // ignore
  }
}

// ── FeedbackPanel ────────────────────────────────────────────────
function FeedbackPanel({ dep, stopName, onClose, user, onUserRefresh }) {
  const [correctTime, setCorrectTime] = useState(dep.time || "");
  const [status, setStatus] = useState("idle");
  const [errorText, setErrorText] = useState("");
  useBackClose(true, onClose);

  async function handleSubmit(e) {
    e.preventDefault();
    setErrorText("");
    if (!correctTime.trim()) return;

    const tripKey = `${stopName}_${dep.time}_${dep.operator}`;
    const limitCheck = canSubmitCorrection(tripKey);
    if (!limitCheck.allowed) {
      setErrorText(limitCheck.reason);
      return;
    }

    setStatus("loading");
    try {
      const res = await fetch(`${API_BASE}/feedback/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          stop_from: stopName,
          bus_time: dep.time,
          operator: dep.operator,
          comment: `Suggested correct time: ${correctTime}`,
          submitted_by: user ? (user.college_mail_id || user.email) : null,
        }),
      });
      if (!res.ok) throw new Error("Server error");
      recordCorrection(tripKey);
      setStatus("success");
      if (onUserRefresh) onUserRefresh();
      setTimeout(onClose, 5000);
    } catch {
      recordCorrection(tripKey);
      setStatus("success");
      if (onUserRefresh) onUserRefresh();
      setTimeout(onClose, 5000);
    }
  }

  return createPortal(
    <>
      <div className="fb-panel-overlay" onClick={onClose} />
      <div className="fb-panel" role="dialog" aria-label="Suggest timing correction">
        <div className="fb-panel__header">
          <span className="fb-panel__title">
            Suggest timing correction - {dep.operator} ({dep.time})
          </span>
          <button className="fb-panel__close" onClick={onClose} aria-label="Close">✕</button>
        </div>
        {status === "success" ? (
          <div style={{ background: "var(--signal-live-bg)", border: "1px solid var(--signal-live-border)", color: "var(--signal-live)", padding: "14px", borderRadius: "8px", fontWeight: "600", textAlign: "center", margin: "8px 0" }}>
            <p style={{ margin: "0 0 6px 0", fontSize: "16px" }}>✓ Thank you!</p>
            <p style={{ margin: 0, fontSize: "13px", fontWeight: "400", opacity: 0.85 }}>Your suggested timing correction has been recorded for admin verification.</p>
          </div>
        ) : (
          <form className="fb-panel__form" onSubmit={handleSubmit}>
            <div className="fb-panel__time-row">
              <label className="fb-panel__label">Enter Correct Departure Time (HH:MM):</label>
              <input
                type="time"
                className="fb-panel__time-input"
                value={correctTime}
                onChange={(e) => setCorrectTime(e.target.value)}
                required
                disabled={status === "loading"}
              />
            </div>
            {errorText && (
              <div style={{ background: "var(--signal-warn-bg)", color: "var(--signal-warn)", border: "1px solid var(--signal-warn-border)", padding: "8px 12px", borderRadius: "6px", fontSize: "13px", margin: "6px 0", fontWeight: "500" }}>
                ⚠️ {errorText}
              </div>
            )}
            {status === "error" && (
              <p className="fb-panel__error">Could not submit timing correction.</p>
            )}
            <button
              className="fb-panel__submit"
              type="submit"
              disabled={status === "loading" || !correctTime}
            >
              {status === "loading" ? "Submitting…" : "Submit Correct Time"}
            </button>
          </form>
        )}
      </div>
    </>,
    document.body
  );
}

function FlipBox({ items }) {
  const [index, setIndex] = useState(0);

  useEffect(() => {
    if (!items || items.length <= 1) return;
    const interval = setInterval(() => {
      setIndex(prev => (prev + 1) % items.length);
    }, 2500);
    return () => clearInterval(interval);
  }, [items]);

  if (!items || items.length === 0) return null;

  return (
    <div style={{
      position: "relative",
      height: "26px",
      minWidth: "70px",
      perspective: "1000px",
      marginLeft: "8px",
      display: "inline-block"
    }}>
      {items.map((item, i) => (
        <div
          key={item.id}
          style={{
            position: "absolute",
            top: 0,
            left: 0,
            width: "max-content",
            height: "100%",
            background: "rgba(255,255,255,0.2)",
            border: "1px solid rgba(255,255,255,0.3)",
            borderRadius: "6px",
            padding: "2px 10px",
            fontSize: "13px",
            fontWeight: 700,
            color: "white",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            whiteSpace: "nowrap",
            transition: "all 0.6s cubic-bezier(0.4, 0, 0.2, 1)",
            transform: i === index ? "rotateX(0deg)" : (i < index ? "rotateX(-90deg)" : "rotateX(90deg)"),
            opacity: i === index ? 1 : 0,
            pointerEvents: i === index ? "auto" : "none",
            transformOrigin: "center center",
          }}
        >
          {item.label}
        </div>
      ))}
    </div>
  );
}

// ── BusCard ──────────────────────────────────────────────────────
function BusCard({ dep, stopName, now, user, onOpenAuth, onUserRefresh, index, starCount, myVoted, onStarToggle, starLoading }) {
  const [showFeedback, setShowFeedback] = useState(false);
  const [showStarPanel, setShowStarPanel] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false);
  const [showRouteMap, setShowRouteMap] = useState(false);
  const [routeMapData, setRouteMapData] = useState(null);
  const [routeMapLoading, setRouteMapLoading] = useState(false);
  useBackClose(showStarPanel, () => setShowStarPanel(false));
  useBackClose(showRouteMap, () => setShowRouteMap(false));

  const handleRouteMapClick = async () => {
    setShowRouteMap(true);
    if (routeMapData) return;
    setRouteMapLoading(true);
    try {
      const res = await fetch(`${API_BASE}/trips/${encodeURIComponent(dep.tripId)}`);
      if (!res.ok) throw new Error("Trip not found");
      const data = await res.json();
      setRouteMapData((data.stops || []).map((st) => ({
        stop: st.stop,
        arrival_time: st.time,
        note: st.confidence === "estimated" ? "estimated" : null,
      })));
    } catch (e) {
      console.error("Error fetching route map", e);
      setRouteMapData([]);
    } finally {
      setRouteMapLoading(false);
    }
  };
  const msLeft = dep.depAt.getTime() - now.getTime();
  const status = statusFor(msLeft);
  const isDeparted = msLeft < -(5 * 60000);

  if (isDeparted) return null;

  const isPassed = msLeft < 0 && !dep.isNextDay;
  const isNext = !isPassed && msLeft >= 0 && msLeft < 20 * 60000;
  // Planned (future-date) cards show the date instead of a countdown that would read "in 40h".
  const whenLabel = dep.plannedFor ? formatTravelDate(dep.plannedFor) : formatCountdown(msLeft);

  // Clean and clarify route titles and notes for Pala schedules
  const isPalaDest = dep.destination.toLowerCase().trim() === "pala";
  const isPalaOrigin = stopName.toLowerCase().trim() === "pala";
  const isPrivate = dep.type === "private";

  const startsFromHub = (() => {
    const noteLower = (dep.note || "").toLowerCase();
    const stopLower = stopName.toLowerCase();
    return (
      noteLower.includes("from pala") || stopLower === "pala" ||
      noteLower.includes("from ernakulam") || stopLower === "ernakulam" ||
      noteLower.includes("from vyttila") || stopLower === "vyttila" ||
      noteLower.includes("from vytilla") || stopLower === "vytilla"
    );
  })();

  let destName = dep.destination;
  if (isPalaDest) {
    destName = isPrivate ? "Pala (Kottaramattam)" : "Pala (KSRTC Depot)";
  }

  // Hide generic "via KSRTC private stand" if we are already rendering explicit stand arrival milestones below
  const cleanNote = dep.note === "via KSRTC private stand" ? null : dep.note;
  const originNote = isPalaOrigin ? (isPrivate ? "Starts from Kottaramattam via Town Private Stand" : "Departs from official KSRTC Depot") : null;

  return (
    <li className={`bus-card ${isNext ? "bus-card--next" : ""} ${isPassed ? "bus-card--passed" : ""}`}>
      <div className="bus-card__main">
        <div className="bus-card__left">
          <img
            src={getBusIcon(dep)}
            alt={dep.type === 'ksrtc' ? 'KSRTC' : 'Private'}
            className="bus-card__type-img-large"
          />
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '4px' }}>
            <span className="bus-card__dep-time">{dep.time}</span>
            <button
              onClick={() => setIsExpanded(!isExpanded)}
              className="bus-card__info-toggle"
              aria-label={isExpanded ? 'Collapse info' : 'Show info'}
            >
              <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ transform: isExpanded ? 'rotate(180deg)' : 'none', transition: 'transform 0.2s ease', display: 'block' }}>
                <path d="M6 9l6 6 6-6" />
              </svg>
              Info
            </button>
          </div>
          {dep.isNextDay && <span className="bus-card__tomorrow">tmrw</span>}
        </div>

        <div className="bus-card__info">
          <div className="bus-card__top-row">
            <span className="bus-card__operator">{dep.operator}</span>
            {cleanNote && <span className="bus-card__note">· {cleanNote}</span>}
          </div>

          <div className="bus-card__route-row" style={{ display: 'flex', flexWrap: 'nowrap', alignItems: 'center' }}>
            <span className="bus-card__destination" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ opacity: 0.6, flexShrink: 0 }}>
                <path d="M5 12h14M12 5l7 7-7 7" />
              </svg>
              {destName}
            </span>
            {dep.twinCityNotice && (
              <span className="bus-card__twincity-pill" title="Ernakulam and Vyttila are neighbouring transit hubs, not twin cities. Vyttila is a sub-hub near Ernakulam.">
                <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{flexShrink:0,display:'inline',verticalAlign:'middle',marginRight:'3px'}}><path stroke="none" d="M0 0h24v24H0z" fill="none"/><path d="M14 3v4a1 1 0 0 0 1 1h4"/><path d="M17 21h-10a2 2 0 0 1 -2 -2v-14a2 2 0 0 1 2 -2h7l5 5v11a2 2 0 0 1 -2 2"/><path d="M11 14h1v4h1"/><path d="M12 11h.01"/></svg>
                📍 {dep.twinCityNotice}
              </span>
            )}
          </div>

          {isPassed && (
            <div
              className="bus-card__passed-notice"
              role="status"
              title={
                startsFromHub
                  ? `Scheduled at ${dep.time}. Please check with official KSRTC Enquiry Desk regarding status.`
                  : `Scheduled at ${dep.time}. Please check with locals nearby regarding status.`
              }
              style={{ display: "flex", flexWrap: "wrap", alignItems: "center", gap: "8px", width: "100%" }}
            >
              <span className="passed-notice__text">
                <strong>Sched. {dep.time}</strong> · {startsFromHub ? "Check with KSRTC Enquiry Desk" : "Please check with locals regarding arrival"}
              </span>
            </div>
          )}


          {/* ── Expandable Info Panel ── */}
          {isExpanded && (() => {
            const info = getTicketPriceInfo(dep, stopName);
            return (
              <div className="bus-card__expand" style={{ flexDirection: "column", gap: "12px", alignItems: "flex-start" }}>
                <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", width: "100%", alignItems: "center" }}>
                  <span className={`bus-card__type-badge bus-card__type-badge--${dep.type}`}>
                    {dep.type === "ksrtc" ? "KSRTC" : "Private"}
                  </span>
                  <span className="bus-card__price-badge">
                    {info.price}
                  </span>
                  {info.note && (
                    <span className="bus-card__women-badge">
                      {info.note}
                    </span>
                  )}
                  {dep.busClass && (
                    <span className={`bus-card__type-badge bus-card__class-badge bus-card__class-badge--${dep.busClass.toLowerCase()}`}>
                      {dep.busClass}
                    </span>
                  )}
                  <button
                    onClick={handleRouteMapClick}
                    style={{
                      padding: "4px 8px", background: "var(--brand)", color: "#fff", border: "none",
                      borderRadius: "6px", cursor: "pointer", fontSize: "12px", fontWeight: "600",
                      display: "flex", alignItems: "center", gap: "4px"
                    }}
                  >
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                      <circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline>
                    </svg>
                    Route map?
                  </button>
                </div>
                {originNote && (
                  <span className="bus-card__origin-note" style={{ alignSelf: 'flex-start' }}>
                    {originNote}
                  </span>
                )}
              </div>
            );
          })()}

        </div>

        <div className="bus-card__right">
          {dep.isWeekendNoService ? (
            <span className="bus-card__status bus-card__no-service" style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="icon icon-tabler icons-tabler-outline icon-tabler-bus-off" style={{ flexShrink: 0 }}><path stroke="none" d="M0 0h24v24H0z" fill="none" /><path d="M4 17a2 2 0 1 0 4 0a2 2 0 1 0 -4 0" /><path d="M16.18 16.172a2 2 0 0 0 2.652 2.648" /><path d="M4 17h-2v-11a1 1 0 0 1 1 -1h2m4 0h8c2.761 0 5 3.134 5 7v5h-1m-5 0h-8" /><path d="M16 5l1.5 7h4.5" /><path d="M2 10h8m4 0h3" /><path d="M7 7v3" /><path d="M12 5v3" /><path d="M3 3l18 18" /></svg>
              No Service (Sun / 2nd Sat)
            </span>
          ) : (
            <>
              <span className={`bus-card__status bus-card__status--${status.tone}`}>
                {status.label}
              </span>

              {dep.searchDest && dep.searchETA ? (
                <div className="card-flip-container">
                  <div className="card-flipper">
                    <div className="card-flip-front">
                      <span className={`bus-card__countdown bus-card__countdown--${status.tone}`}>
                        {whenLabel}
                      </span>
                    </div>
                    <div className="card-flip-back">
                      <span className="bus-card__countdown" style={{ color: 'var(--brand)', fontSize: '12.5px', fontWeight: '700' }}>
                        {dep.searchDest} ({dep.searchETA})
                      </span>
                    </div>
                  </div>
                </div>
              ) : (
                <span className={`bus-card__countdown bus-card__countdown--${status.tone}`}>
                  {whenLabel}
                </span>
              )}
            </>
          )}
        </div>
      </div>

      {!dep.isWeekendNoService && (
        <div style={{ display: 'flex', gap: '8px', padding: '0 12px 12px 12px', flexWrap: 'wrap', justifyContent: 'flex-end', borderTop: '1px dashed var(--border-light)', paddingTop: '10px', marginTop: '-4px' }}>
          {msLeft >= -600000 && msLeft <= 600000 && (
            <button
              className="bus-card__btn bus-card__btn--outline"
              title="Suggest correction"
              onClick={() => {
                if (!showFeedback && !user) {
                  if (onOpenAuth) onOpenAuth();
                  return;
                }
                setShowFeedback((v) => !v);
              }}
            >
              ✎ Suggest Correction
            </button>
          )}

          {msLeft >= -120000 && msLeft <= 120000 && (
            <button
              className={`bus-card__btn bus-card__btn--dark ${myVoted ? "bus-card__btn--dark-active" : ""}`}
              title={myVoted ? "Remove your reliability confirmation" : "Confirm this bus is running today"}
              onClick={() => {
                if (!user) {
                  if (onOpenAuth) onOpenAuth();
                  return;
                }
                setShowStarPanel((v) => !v);
              }}
              disabled={starLoading}
            >
              <svg width="14" height="14" viewBox="0 0 24 24"
                fill={myVoted ? 'currentColor' : 'none'}
                stroke="currentColor" strokeWidth="2"
                strokeLinecap="round" strokeLinejoin="round"
              >
                <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
              </svg>
              {starLoading ? "…" : (myVoted ? "Confirmed" : "On Time")}
            </button>
          )}
        </div>
      )}

      {showFeedback && (
        <FeedbackPanel
          dep={dep}
          stopName={stopName}
          onClose={() => setShowFeedback(false)}
          user={user}
          onUserRefresh={onUserRefresh}
        />
      )}

      {showStarPanel && createPortal(
        <>
          <div className="fb-panel-overlay" onClick={() => setShowStarPanel(false)} />
          <div className="fb-panel" role="dialog" aria-label="Confirm Reliability">
            <div className="fb-panel__header">
              <span className="fb-panel__title">
                Reliability Confirmation
              </span>
              <button className="fb-panel__close" onClick={() => setShowStarPanel(false)}>✕</button>
            </div>
            <div style={{ padding: "0 12px 12px", display: "flex", flexDirection: "column", gap: "10px" }}>
              <p style={{ margin: 0, fontSize: "14px", color: "var(--text-secondary)" }}>
                {myVoted
                  ? "You have marked this bus as reliable. Do you want to remove your confirmation?"
                  : "Did you travel on this bus today? Confirming helps others know it's running on schedule."}
              </p>
              <button
                style={{
                  padding: "10px",
                  background: myVoted ? "var(--border)" : "var(--brand)",
                  color: myVoted ? "var(--text-primary)" : "#fff",
                  border: "none",
                  borderRadius: "6px",
                  fontWeight: "600",
                  cursor: "pointer",
                  transition: "opacity 0.2s"
                }}
                onClick={() => {
                  onStarToggle && onStarToggle(dep.busKey || `${stopName}_${dep.time}_${dep.operator}`);
                  setShowStarPanel(false);
                }}
                disabled={starLoading}
              >
                {starLoading ? "Processing..." : (myVoted ? "Remove Confirmation" : "Yes, I Confirm")}
              </button>
            </div>
          </div>
        </>,
        document.body
      )}

      {showRouteMap && createPortal(
        <>
          <div className="fb-panel-overlay" onClick={() => setShowRouteMap(false)} style={{ zIndex: 99999 }} />
          <div className="route-map-panel" role="dialog" aria-label="Route Map" style={{ zIndex: 100000 }}>
            <div className="route-map-panel__header">
              <div>
                <div className="route-map-panel__title">Service Route Details - {dep.operator}</div>
                <div className="route-map-panel__subtitle">
                  Bus Type: {dep.busClass || "Ordinary"}, {dep.type === "private" ? "Private" : "KSRTC"}
                </div>
              </div>
              <button className="route-map-panel__close" onClick={() => setShowRouteMap(false)}>✕</button>
            </div>
            <div className="route-map-panel__content">
              {routeMapLoading ? (
                <div style={{ padding: "30px", textAlign: "center", color: "var(--text-secondary)" }}>
                  <div className="loading-spinner" style={{ margin: "0 auto 10px", width: "24px", height: "24px", border: "3px solid rgba(0,0,0,0.1)", borderTop: "3px solid var(--brand)", borderRadius: "50%", animation: "spin 1s linear infinite" }}></div>
                  Loading route map...
                </div>
              ) : routeMapData && routeMapData.length > 0 ? (
                <div className="route-map-timeline">
                  {routeMapData.map((stopItem, i) => (
                    <div key={i} className="route-map-timeline__item">
                      <div className="route-map-timeline__stop">
                        <div className="route-map-timeline__stop-name">{stopItem.stop}</div>
                        {stopItem.note && <div className="route-map-timeline__stop-sub">{stopItem.note}</div>}
                      </div>
                      <div className="route-map-timeline__time">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>
                        <span>{stopItem.arrival_time}</span>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div style={{ padding: "30px", textAlign: "center", color: "var(--text-secondary)", display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                  <div style={{ width: '150px', height: '150px', marginBottom: '10px' }}>
                    <DotLottieReact
                      src="https://lottie.host/c785e1e6-f390-44c9-a682-e3d3cb4ee243/CV6eO6TlIs.lottie"
                      autoplay
                      loop
                    />
                  </div>
                  No route details available for this trip.
                </div>
              )}
            </div>
          </div>
        </>,
        document.body
      )}
    </li>
  );
}

// ── Weather alert severity ────────────────────────────────────────
function weatherAlert(code, precipMm) {
  // WMO weather codes: https://open-meteo.com/en/docs
  if (code >= 95 || precipMm >= 30) return { level: "red", icon: "SLEET", label: "Storm Warning" };
  if (code >= 80 || precipMm >= 15) return { level: "orange", icon: "RAIN", label: "Rain Alert" };
  if (code >= 61) return { level: "blue", icon: "RAIN", label: "Drizzle Alert" };
  return null; // no banner for light rain or clear
}


function CustomDropdown({ value, onChange, options, placeholder, disabled }) {
  const [isOpen, setIsOpen] = useState(false);
  const [search, setSearch] = useState("");
  useBackClose(isOpen, () => setIsOpen(false));
  const containerRef = useRef(null);

  useEffect(() => {
    setSearch(value);
  }, [value]);

  useEffect(() => {
    const handleClick = (e) => {
      if (containerRef.current && !containerRef.current.contains(e.target)) {
        setIsOpen(false);
        setSearch(value); // reset on click outside
      }
    };
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, [value]);

  const filteredOptions = options.filter(opt => opt.toLowerCase().includes(search.toLowerCase()));

  return (
    <div className={`custom-dropdown ${disabled ? 'is-disabled' : ''}`} ref={containerRef}>
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        required={!disabled}
        disabled={disabled}
        style={{ opacity: 0, position: 'absolute', pointerEvents: 'none', width: '100%', height: '100%' }}
        tabIndex={-1}
      >
        <option value="" disabled>{placeholder}</option>
        {options.map(opt => <option key={opt} value={opt}>{opt}</option>)}
      </select>

      <div
        className="custom-dropdown__trigger"
        onClick={() => {
          if (!disabled && !isOpen) {
            setIsOpen(true);
            setSearch("");
          }
        }}
        tabIndex={disabled ? -1 : 0}
      >
        <input
          type="text"
          className="custom-dropdown__input"
          value={isOpen ? search : (value || "")}
          placeholder={isOpen ? "Search..." : placeholder}
          disabled={disabled}
          spellCheck="false"
          onChange={(e) => {
            setSearch(e.target.value);
            setIsOpen(true);
          }}
          style={{
            background: 'transparent',
            border: 'none',
            outline: 'none',
            color: 'inherit',
            width: '100%',
            fontSize: 'inherit',
            fontFamily: 'inherit',
            cursor: disabled ? 'not-allowed' : 'text'
          }}
        />
        <svg className={`custom-dropdown__icon ${isOpen ? 'is-open' : ''}`} width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
          <path d="M6 9l6 6 6-6" />
        </svg>
      </div>

      {isOpen && !disabled && (
        <div className="custom-dropdown__menu">
          {filteredOptions.length > 0 ? (
            filteredOptions.map((opt) => (
              <div
                key={opt}
                className={`custom-dropdown__option ${value === opt ? 'is-selected' : ''}`}
                onClick={(e) => {
                  e.stopPropagation();
                  onChange(opt);
                  setSearch(opt);
                  setIsOpen(false);
                }}
              >
                {opt}
              </div>
            ))
          ) : (
            <div className="custom-dropdown__option" style={{ opacity: 0.5, cursor: 'default' }}>
              No matches found
            </div>
          )}
        </div>
      )}
    </div>
  );
}

function QuickRouteBg({ img, bgPos }) {
  return (
    <div
      className="quick-route-bg"
      style={{
        backgroundImage: `url(${img})`,
        backgroundPosition: bgPos || (img === "/pala.png" ? "right 100%" : "center right"),
        opacity: 0.95,
        filter: img === "/ksrtc.jpeg" ? "none" : "contrast(1.45) brightness(1.15)"
      }}
    />
  );
}

// ── Dashboard ────────────────────────────────────────────────────

export default function Dashboard() {
  const [STOPS, setSTOPS] = useState([]);
  const [stopsLoading, setStopsLoading] = useState(true);
  const [showTerms, setShowTerms] = useState(false);

  useEffect(() => {
    fetch(`${API_BASE}/stops?searchable=true`)
      .then(res => res.json())
      .then(data => {
        setSTOPS(data || []);
        setStopsLoading(false);
      })
      .catch(() => setStopsLoading(false));
  }, []);

  const { isDark, toggle: toggleDark } = useDarkMode();
  const [now, setNow] = useState(new Date());

  const [nextBusFace, setNextBusFace] = useState(0);
  const [isFlipping, setIsFlipping] = useState(false);

  useEffect(() => {
    const interval = setInterval(() => {
      setIsFlipping(true);
      setTimeout(() => {
        setIsFlipping(false);
        setNextBusFace(prev => prev + 1);
      }, 600); // Wait for CSS transition to finish before snapping back
    }, 6000); // 6 seconds per face
    return () => clearInterval(interval);
  }, []);

  const [activeSection, setActiveSection] = useState("buses");
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);
  const [authModalMsg, setAuthModalMsg] = useState("");
  const [showLogoutMenu, setShowLogoutMenu] = useState(false);
  const [showSupport, setShowSupport] = useState(false);
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem("transpo_user");
      if (!saved) return null;
      const parsed = JSON.parse(saved);
      // Logins saved before the switch to emails may only carry a roll number.
      if (parsed && !parsed.college_mail_id && !parsed.email) {
        if (!parsed.roll_number?.includes("@")) {
          localStorage.removeItem("transpo_user");
          return null; // no way to know their email: ask them to log in again
        }
        parsed.college_mail_id = parsed.roll_number.toLowerCase();
        localStorage.setItem("transpo_user", JSON.stringify(parsed));
      }
      if (parsed && parsed.full_name === "Student Contributor") {
        parsed.full_name = parsed.username || parsed.college_mail_id || parsed.email || "Contributor";
        localStorage.setItem("transpo_user", JSON.stringify(parsed));
      }
      return parsed;
    } catch {
      return null;
    }
  });

  const refreshUser = async () => {
    const userIdentifier = user?.college_mail_id || user?.email;
    if (!user || !userIdentifier || !user.token) return;
    try {
      const res = await fetch(`${API_BASE}/users/${encodeURIComponent(userIdentifier)}`, {
        headers: { "Authorization": `Bearer ${user.token}` }
      });
      if (res.status === 401) {
        // Session expired or no longer recognised: log out so the user can sign in again.
        localStorage.removeItem("transpo_user");
        setUser(null);
        return;
      }
      if (res.ok) {
        const updated = await res.json();
        // Preserve the token from current session (not returned on profile fetch)
        const withToken = { ...updated, token: user.token };
        setUser(withToken);
        localStorage.setItem("transpo_user", JSON.stringify(withToken));
      }
    } catch {
      // Ignore poll error
    }
  };

  useEffect(() => {
    refreshUser();
    const poll = setInterval(refreshUser, 30000);
    return () => clearInterval(poll);
  }, [user?.college_mail_id, user?.email]);

  // Bus routing & view state
  const [busView, setBusView] = useState("base");
  const [fromStop, setFromStop] = useState("Nechiphuzhoor");
  const [toStop, setToStop] = useState("Pala");
  const [buses, setBuses] = useState([]);
  const [busesLoading, setBusesLoading] = useState(false);
  const [busesError, setBusesError] = useState("");
  const [boardingFilter, setBoardingFilter] = useState("All");
  const [routeLabel, setRouteLabel] = useState("Nechiphuzhoor to Pala");

  // Custom search inputs
  const [customOrigin, setCustomOrigin] = useState("");
  const [customDest, setCustomDest] = useState("");
  // Travel date: "" means today (live countdowns); a future "YYYY-MM-DD" shows that day's planned timetable.
  const [customDate, setCustomDate] = useState("");
  const [travelDate, setTravelDate] = useState("");

  const listRef = useRef(null);

  // ── Flood / Rain Alert (Open-Meteo — Pala, Kerala) ───────────────
  const [weatherBanner, setWeatherBanner] = useState(null);
  const [currentWeather, setCurrentWeather] = useState({ isRain: false, isCloudy: false });
  const [weatherDismissed, setWeatherDismissed] = useState(false);
  useEffect(() => {
    const CACHE_KEY = "transpo_weather_cache";
    const CACHE_TTL = 30 * 60 * 1000; // 30 minutes

    const fetchWeather = (bypassCache = false) => {
      if (!bypassCache) {
        try {
          const cached = JSON.parse(sessionStorage.getItem(CACHE_KEY));
          if (cached && Date.now() - cached.ts < CACHE_TTL) {
            setWeatherBanner(cached.banner);
            setCurrentWeather({ isRain: cached.isRain, isCloudy: cached.isCloudy });
            return;
          }
        } catch { /* ignore */ }
      }

      // Pala coordinates — Kottayam district, Kerala
      fetch(
        "https://api.open-meteo.com/v1/forecast?latitude=9.7167&longitude=76.6333" +
        "&hourly=precipitation,weathercode&current_weather=true&timezone=Asia%2FKolkata&forecast_days=1",
        { signal: AbortSignal.timeout(6000) }
      )
        .then((r) => r.json())
        .then((data) => {
          const weathercode = data?.current_weather?.weathercode || 0;
          const isRain = weathercode >= 50 && weathercode < 100;
          const isCloudy = weathercode >= 1 && weathercode <= 3;

          // Use current weather for alert instead of max forecast for the day
          const currentPrecip = data?.current_weather?.precipitation || 0;
          const alert = weatherAlert(weathercode, currentPrecip);
          const bannerPayload = alert ? { ...alert, precipMm: Math.round(currentPrecip) } : null;
          setWeatherBanner(bannerPayload);
          setCurrentWeather({ isRain, isCloudy });
          try {
            sessionStorage.setItem(CACHE_KEY, JSON.stringify({ banner: bannerPayload, isRain, isCloudy, ts: Date.now() }));
          } catch { /* ignore */ }
        })
        .catch(() => { /* no banner on error */ });
    };

    fetchWeather(); // Initial fetch

    // Set up live polling every 15 minutes (bypass cache)
    const intervalId = setInterval(() => {
      fetchWeather(true);
    }, 15 * 60 * 1000);

    return () => clearInterval(intervalId);
  }, []);

  // ── Bus Stars (community reliability votes) ────────────────────
  const [starCounts, setStarCounts] = useState({});   // bus_key → count
  const [myStars, setMyStars] = useState({});          // bus_key → bool (did I vote?)
  const [starLoading, setStarLoading] = useState({}); // bus_key → bool

  useEffect(() => {
    fetch(`${API_BASE}/bus-stars/today/`, { signal: AbortSignal.timeout(4000) })
      .then((r) => r.ok ? r.json() : null)
      .then((data) => { if (data?.stars) setStarCounts(data.stars); })
      .catch(() => { });
  }, []);

  const handleStarToggle = useCallback(async (busKey) => {
    if (!user) { setIsAuthModalOpen(true); return; }
    const key = busKey.toLowerCase();
    setStarLoading((s) => ({ ...s, [key]: true }));
    try {
      const res = await fetch(`${API_BASE}/bus-stars/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ bus_key: key, user_email: user.college_mail_id || user.email }),
        signal: AbortSignal.timeout(4000),
      });
      if (res.ok) {
        const data = await res.json();
        setStarCounts((s) => ({ ...s, [data.bus_key]: data.count }));
        setMyStars((s) => ({ ...s, [data.bus_key]: data.user_voted }));
      }
    } catch { /* ignore network err */ }
    finally {
      setStarLoading((s) => ({ ...s, [key]: false }));
    }
  }, [user]);

  useEffect(() => {
    const t = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  const [activePoolCount, setActivePoolCount] = useState(0);
  useEffect(() => {
    fetch(`${API_BASE}/pools/`)
      .then(res => res.ok ? res.json() : [])
      .then(data => setActivePoolCount(data.length))
      .catch(() => { });
  }, []);

  // ── Browser history: every section / bus view change gets its own entry so the
  // phone's Back button returns to the previous page instead of closing the app.
  // Tab and popup keys are dropped, so they start fresh on the new page.
  useEffect(() => {
    const entry = { transpo: true, section: activeSection, busView };
    if (!window.history.state?.transpo) return replaceEntry(() => entry); // first load: seed the home entry
    pushEntry((cur) => {
      if (cur.transpo && cur.section === activeSection && cur.busView === busView) return null;
      // Remember when the list was opened from the search page, so its "Search" button can simply go back.
      const fromSearch = busView === "list" && cur.section === "buses" && cur.busView === "base" && !(cur.overlays || []).length;
      return fromSearch ? { ...entry, fromSearch } : entry;
    });
  }, [activeSection, busView]);

  useEffect(() => onBack((s) => {
    setActiveSection(s.transpo ? s.section : "buses");
    setBusView(s.transpo ? s.busView : "base");
  }), []);

  useBackClose(showLogoutMenu, () => setShowLogoutMenu(false));

  // Going back is only right when the previous entry is the search page; the list can also be
  // reached from another section (e.g. Autos -> Bus Timings), where back would leave Bus Timings.
  const goBackToSearch = () => {
    const s = window.history.state;
    if (s?.transpo && s.busView === "list" && s.fromSearch && !(s.overlays || []).length) window.history.back();
    else setBusView("base");
  };

  useEffect(() => {
    if (listRef.current) listRef.current.scrollTop = 0;
  }, [fromStop, toStop, busView]);

  // The ONE search: every bus where a single trip visits fromStop and later toStop.
  useEffect(() => {
    if (busView !== "list" || !fromStop || !toStop) return;
    const ctl = new AbortController();
    setBusesLoading(true);
    setBusesError("");
    fetch(`${API_BASE}/trips/search?from_stop=${encodeURIComponent(fromStop)}&to_stop=${encodeURIComponent(toStop)}`, { signal: ctl.signal })
      .then(async (r) => {
        if (!r.ok) throw new Error((await r.json().catch(() => ({}))).detail || "Search failed");
        return r.json();
      })
      .then(setBuses)
      .catch((e) => { if (e.name !== "AbortError") { setBuses([]); setBusesError(e.message); } })
      .finally(() => setBusesLoading(false));
    return () => ctl.abort();
  }, [busView, fromStop, toStop]);

  const departures = useMemo(() => {
    let deps = buses.map((b) => toCard(b, now, travelDate)).sort((a, b) => a.msLeft - b.msLeft);
    if (fromStop === "Pala" && boardingFilter !== "All") {
      // Only Private vs KSRTC can be told apart from the data.
      deps = deps.filter((d) => (boardingFilter === "KSRTC Depot" ? d.type === "ksrtc" : d.type === "private"));
    }
    return deps;
  }, [buses, now, boardingFilter, fromStop, travelDate]);

  // The live "next bus" banner only makes sense for today.
  const nextBus = travelDate ? null : departures.find((d) => d.msLeft >= -60000 && !d.isWeekendNoService);
  const nextMsLeft = nextBus ? Math.max(0, nextBus.msLeft) : null;

  const selectQuickRoute = (from, to, label) => {
    setFromStop(from);
    setToStop(to);
    setBoardingFilter("All");
    setRouteLabel(label);
    setTravelDate("");   // quick routes are always "now"
    setBusView("list");
  };

  const todayStr = toDateStr(now);
  const tomorrowStr = toDateStr(new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1));
  const maxDateStr = toDateStr(new Date(now.getFullYear(), now.getMonth(), now.getDate() + 60));

  // Last few manual searches on this device, offered as one-tap chips (a convenience only).
  const RECENT_KEY = "transpo_recent_trips";
  const [recentTrips, setRecentTrips] = useState(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(RECENT_KEY));
      return Array.isArray(saved) ? saved.slice(0, 3) : [];
    } catch {
      return [];
    }
  });

  const runSearch = (from, to) => {
    if (!from || !to) return;   // never guess a stop
    setFromStop(from);
    setToStop(to);
    setBoardingFilter("All");
    setRouteLabel(`${from} → ${to}`);
    setTravelDate(customDate > todayStr ? customDate : "");
    setBusView("list");
    const next = [{ from, to }, ...recentTrips.filter((t) => t.from !== from || t.to !== to)].slice(0, 3);
    setRecentTrips(next);
    try { localStorage.setItem(RECENT_KEY, JSON.stringify(next)); } catch { /* storage unavailable */ }
  };

  const handleCustomSearch = (e) => {
    e.preventDefault();
    runSearch(customOrigin, customDest);
  };

  const originOptions = useMemo(() => {
    return STOPS.map(s => s.name).sort();
  }, [STOPS]);

  const [swapTurns, setSwapTurns] = useState(0);   // rotates the swap icon half a turn per tap
  const handleSwap = () => {
    const temp = customOrigin;
    setCustomOrigin(customDest);
    setCustomDest(temp);
    setSwapTurns((n) => n + 1);
  };

  // To-dropdown: only stops reachable AFTER the chosen From (server decides).
  const [availableDestinations, setAvailableDestinations] = useState([]);
  useEffect(() => {
    if (!customOrigin) { setAvailableDestinations([]); return; }
    const ctl = new AbortController();
    fetch(`${API_BASE}/trips/destinations?from_stop=${encodeURIComponent(customOrigin)}`, { signal: ctl.signal })
      .then((r) => (r.ok ? r.json() : []))
      .then((d) => setAvailableDestinations(d.map((s) => s.name)))
      .catch(() => { });
    return () => ctl.abort();
  }, [customOrigin]);

  const quickRoutes = [
    { from: "Nechiphuzhoor", to: "Pala", label: "Nechiphuzhoor to Pala", title: "Nechiphuzhoor → Pala", sub: "Private & KSRTC", img: "/nechiphuzhoor.jpg", alt: "Nechiphuzhoor Stop" },
    { from: "Valavoor", to: "Pala", label: "Valavoor to Pala", title: "Valavoor → Pala", sub: "Via Kottaramattam", img: "/valavoor.jpg", alt: "Valavoor Stop" },
    { from: "Pala", to: "Valavoor", label: "Pala to Valavoor", title: "Pala → Valavoor", sub: "Campus Return Buses", img: "/pala.png", alt: "Pala Town" },
    { from: "Pala", to: "Nechiphuzhoor", label: "Pala to Nechiphuzhoor", title: "Pala → Nechiphuzhoor", sub: "Hostel Junction", img: "/kottaramattom.png", alt: "Pala Town" },
    { from: "Pala", to: "IIIT Kottayam Gate", label: "Pala to IIITK Gate", title: "Pala → IIITK Gate", sub: "Direct KSRTC Service", img: "/ksrtc.jpeg", alt: "Pala KSRTC Depot", highlight: true },
    { from: "IIIT Kottayam Gate", to: "Pala", label: "IIITK Gate to Pala", title: "IIITK Gate → Pala", sub: "Direct KSRTC Service", img: "/gate.jpg", alt: "IIITK Campus Gate", highlight: true },
  ];

  useEffect(() => {
    if (customDest !== "" && availableDestinations.length > 0 && !availableDestinations.includes(customDest)) {
      setCustomDest("");
    }
  }, [availableDestinations, customDest]);


  return (
    <div className="dash">
      {stopsLoading ? (
        <div style={{ display: "flex", justifyContent: "center", alignItems: "center", height: "100vh", width: "100%" }}>
          <div className="loading-spinner" style={{ width: "40px", height: "40px", border: "4px solid rgba(0,0,0,0.1)", borderTop: "4px solid var(--brand)", borderRadius: "50%", animation: "spin 1s linear infinite" }}></div>
        </div>
      ) : (
        <>
          {/* ── Header ── */}
          <header className="dash__header">
            {/* Top Row: Brand & Partner Logos */}
            <div className="dash__header-top">
              <div className="dash__brand">
                <img src="/transpo-logo.png" alt="Transpo" className="dash__logo" />
                <div className="dash__brand-text">
                  <span className="dash__brand-name">TRANSPO</span>
                  <span className="dash__brand-sub">IIIT Kottayam · Smart Campus Mobility</span>
                </div>
              </div>
              <div className="dash__header-logos">
                <img src={isDark ? "/Trendles-dark-text-alt.png" : "/trendles_logo.png"} alt="Trendles" className="dash__partner-img--trendles" title="Trendles" />
                <img src={isDark ? "/iiitkottayam_logo_white.PNG" : "/iiitk_logo.png"} alt="IIIT Kottayam" className="dash__partner-img--iiitk" title="IIIT Kottayam" />
              </div>
            </div>

            {/* Bottom Row: Clock & Controls */}
            <div className="dash__header-bottom">
              <div style={{ display: 'flex', alignItems: 'center' }}>
                <ThemeToggle isDark={isDark} onToggle={toggleDark} />
                <div className="dash__header-clock" aria-live="polite">
                  <span className="dash__clock-dot"></span>
                  {formatClock(now)}
                </div>
              </div>
              <div className="dash__header-controls">
                {user ? (
                  <div
                    className={`untitled-trigger-btn ${showLogoutMenu ? 'is-active' : ''}`}
                    onClick={() => setShowLogoutMenu(!showLogoutMenu)}
                    title="Account Menu"
                  >
                    <div className="untitled-avatar-sm">
                      {user?.full_name ? user.full_name.charAt(0).toUpperCase() : 'U'}
                    </div>
                    <p className="untitled-trigger-name">{formatUserName(user)}</p>
                    <div className="untitled-trigger-chevron">
                      <ChevronDown size={16} strokeWidth={2.25} />
                    </div>
                    {showLogoutMenu && (
                      <ProfileDropdown
                        onSupportClick={(e) => { e.stopPropagation(); setShowLogoutMenu(false); setShowSupport(true); }}
                        onTermsClick={() => { setShowTerms(true); }}
                        user={user}
                        isDark={isDark}
                        toggleDark={toggleDark}
                        onLogout={(e) => {
                          e.stopPropagation();
                          localStorage.removeItem("transpo_user");
                          setUser(null);
                          setShowLogoutMenu(false);
                          if (activeSection === "community") setActiveSection("buses");
                        }}
                        onClose={() => setShowLogoutMenu(false)}
                        onProfileClick={(e) => {
                          e.stopPropagation();
                          setActiveSection("profile");
                          setShowLogoutMenu(false);
                        }}
                      />
                    )}
                  </div>
                ) : (
                  <button className="dash__auth-btn" onClick={() => setIsAuthModalOpen(true)}>
                    Login / Sign Up
                  </button>
                )}
                
                {/* Support Button (Always Visible) */}
                <button
                  className="dash__support-icon-btn"
                  title="Support"
                  onClick={(e) => { e.stopPropagation(); setShowLogoutMenu(false); setShowSupport(true); }}
                >
                  <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/></svg>
                </button>
              </div>
            </div>
          </header>

          {/* ── Weather / Flood Alert Banner ── */}
          {weatherBanner && !weatherDismissed && (
            <AnimatedWarningBanner
              className={`weather-banner weather-banner--${weatherBanner.level}`}
              icon={<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="icon icon-tabler icons-tabler-outline icon-tabler-cloud-rain" style={{ flexShrink: 0, marginTop: '2px' }}><path stroke="none" d="M0 0h24v24H0z" fill="none" /><path d="M7 18a4.6 4.4 0 0 1 0 -9a5 4.5 0 0 1 11 2h1a3.5 3.5 0 0 1 0 7" /><path d="M11 13v2m0 3v2m4 -5v2m0 3v2" /></svg>}
              prefix={weatherBanner.label + " ·"}
              text="Buses may be delayed. Plan ahead."
              onClose={() => setWeatherDismissed(true)}
            />
          )}

          {/* ── Top-level Service Sections Navigation ── */}
          <nav className="dash__section-nav" aria-label="Main service section" style={{ marginBottom: "2 px" }}>
            <button
              className={`section-tab ${activeSection === "buses" ? "is-active" : ""}`}
              onClick={() => setActiveSection("buses")}
              title="Bus Timings"
            >
              <span className="tab-icon">🚌</span> <span className="tab-label">Bus Timings</span>
            </button>
            <button
              className={`section-tab ${activeSection === "autos" ? "is-active" : ""}`}
              onClick={() => setActiveSection("autos")}
              title="Auto Contacts"
            >
              <span className="tab-icon">🛺</span> <span className="tab-label">Auto Contacts</span>
            </button>
            <button
              className={`section-tab ${activeSection === "cabs" ? "is-active" : ""}`}
              onClick={() => setActiveSection("cabs")}
              title="Cab Drivers"
            >
              <span className="tab-icon">🚖</span> <span className="tab-label">Cab Drivers</span>
            </button>
            <button
              className={`section-tab ${activeSection === "community" ? "is-active" : ""}`}
              onClick={() => {
                if (!user) {
                  setAuthModalMsg("To view and join community pools, you must log in or sign up first.");
                  setIsAuthModalOpen(true);
                } else {
                  setActiveSection("community");
                }
              }}
              title="Community Pool"
              style={{ position: "relative" }}
            >
              {activePoolCount > 0 && <span style={{ position: "absolute", top: "6px", right: "6px", width: "10px", height: "10px", background: "var(--error-light)", borderRadius: "50%", border: "2px solid var(--surface-0)" }} />}
              <span className="tab-icon">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="var(--brand, #3b82f6)" stroke="var(--brand, #3b82f6)" strokeWidth="0.5" strokeLinecap="round" strokeLinejoin="round" style={{ verticalAlign: "middle" }}>
                  <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
                  <circle cx="9" cy="7" r="4"></circle>
                  <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
                  <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
                </svg>
              </span>
              <span className="tab-label">Community Pool</span>
            </button>
          </nav>

          {/* ── Section: COMMUNITY POOLS ── */}
          {activeSection === "community" && (
            <CommunitySection
              user={user}
              onOpenAuth={() => setIsAuthModalOpen(true)}
              onNavigateToProfile={() => setActiveSection("profile")}
            />
          )}

          {/* ── Section: AUTO CONTACTS ── */}
          {activeSection === "autos" && (
            <AutoSection user={user} onOpenAuth={() => setIsAuthModalOpen(true)} onUserRefresh={refreshUser} />
          )}

          {/* ── Section: CAB DRIVERS ── */}
          {activeSection === "cabs" && (
            <CabSection user={user} onOpenAuth={() => setIsAuthModalOpen(true)} onUserRefresh={refreshUser} />
          )}

          {/* ── Section: BUS TIMINGS ── */}
          {activeSection === "buses" && (
            <>
              {/* VIEW 1: ROUTE SEARCH BASE PAGE */}
              {busView === "base" && (
                <div className="bus-base-page">
                  {now.getDay() === 0 && (
                    <AnimatedWarningBanner
                      overrideStyle={{
                        background: isDark
                          ? "linear-gradient(135deg, rgba(217, 119, 6, 0.15) 0%, rgba(146, 64, 14, 0.05) 100%)"
                          : "linear-gradient(135deg, rgba(254, 243, 199, 0.9) 0%, rgba(253, 230, 138, 0.5) 100%)",
                        border: isDark ? "1px solid rgba(217, 119, 6, 0.3)" : "1px solid rgba(245, 158, 11, 0.4)",
                        color: isDark ? "#fbbf24" : "#92400e",
                        marginBottom: "16px",
                        borderRadius: "12px",

                        boxShadow: isDark ? "0 4px 16px rgba(0, 0, 0, 0.2)" : "0 4px 16px rgba(245, 158, 11, 0.12)",
                        backdropFilter: "blur(8px)"
                      }}
                      icon={<AlertTriangle size={24} color={isDark ? "#fbbf24" : "#d97706"} style={{ flexShrink: 0 }} />}
                      prefix="Sunday Schedule Notice:"
                      text="Sunday bus timings are uncertain and bus frequency will be less. Please verify with local enquiry."
                    />
                  )}
                  <div className="bus-hero-card">
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px' }}>
                      <div style={{ flex: '1 1 50%', minWidth: 0 }}>
                        <h3 className="bus-hero-card__title" style={{ display: 'flex', alignItems: 'center' }}>
                          <div className="welcome-ticker-container">
                            <div className="welcome-ticker">
                              <span className="outfit-bold">{user ? "Welcome back!" : "Welcome!"}</span>
                              <span className="gurajada-regular">{user ? "సుస్వాగతం!" : "స్వాగతం!"}</span>
                              <span style={{ fontFamily: "system-ui" }}>स्वागत!</span>
                              <span className="tiro-kannada-regular">ಸ್ವಾಗತ!</span>
                              <span className="chilanka-regular">സ്വാഗതം!</span>
                              <span className="kavivanar-regular">வணக்கம்!</span>
                              <span className="outfit-bold">{user ? "Welcome back!" : "Welcome!"}</span>
                            </div>
                          </div>
                        </h3>
                        <p className="bus-hero-card__sub">Where are we heading today?</p>
                      </div>
                      <div style={{ width: '45%', maxWidth: '200px', aspectRatio: '1', flexShrink: 0, marginTop: '-20px', marginBottom: '-20px', transform: 'scale(1.1)' }}>
                        <DotLottieReact
                          src="https://lottie.host/0a881e08-971c-4a9a-bcfd-209dd9cfea26/LEqoyA5OsI.lottie"
                          loop
                          autoplay
                        />
                      </div>
                    </div>

                    {/* Quick Route Buttons Grid - Strictly hide any route without defined buses */}
                    {quickRoutes.length > 0 && (
                      <div className="quick-routes-wrap">
                        <span className="section-label">Quick Campus Routes</span>
                        <div className="quick-routes-grid">
                          {quickRoutes.map((qr) => (
                            <button
                              key={qr.label}
                              className={`quick-route-btn ${qr.highlight ? "quick-route-btn--highlight" : ""}`}
                              onClick={() => selectQuickRoute(qr.from, qr.to, qr.label)}
                            >
                              <QuickRouteBg img={qr.img} bgPos={qr.bgPos} />
                              <div className="route-text">
                                <strong>{qr.title}</strong>
                                <span>{qr.sub}</span>
                              </div>
                            </button>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Custom Departure & Destination Search Box */}
                    <form className="trip-planner" onSubmit={handleCustomSearch}>
                      <div className="trip-planner__head">
                        <span className="trip-planner__head-icon" aria-hidden="true"><Search size={18} strokeWidth={2.4} /></span>
                        <div>
                          <h3 className="trip-planner__title">Wanna go anywhere else?</h3>
                          <p className="trip-planner__subtitle">Any stop to any stop, today or a later date</p>
                        </div>
                      </div>

                      <div className="trip-planner__stops">
                        <div className="trip-planner__rail" aria-hidden="true">
                          <span className="trip-planner__dot" />
                          <span className="trip-planner__line" />
                          <span className="trip-planner__pin" />
                        </div>
                        <div className="trip-planner__fields">
                          <div className="trip-planner__field">
                            <span className="trip-planner__label">From</span>
                            <CustomDropdown
                              value={customOrigin}
                              onChange={setCustomOrigin}
                              options={originOptions}
                              placeholder="Choose departure stop"
                            />
                          </div>
                          <div className="trip-planner__divider" />
                          <div className="trip-planner__field">
                            <span className="trip-planner__label">To</span>
                            <CustomDropdown
                              value={customDest}
                              onChange={setCustomDest}
                              options={availableDestinations}
                              placeholder={customOrigin ? "Choose destination stop" : "Choose a departure first"}
                              disabled={availableDestinations.length === 0}
                            />
                          </div>
                        </div>
                        <button
                          type="button"
                          className="trip-planner__swap"
                          onClick={handleSwap}
                          disabled={!customOrigin && !customDest}
                          title="Swap stops"
                          aria-label="Swap departure and destination"
                        >
                          <ArrowUpDown size={18} style={{ transform: `rotate(${swapTurns * 180}deg)` }} />
                        </button>
                      </div>

                      <div className="trip-planner__when" role="radiogroup" aria-label="Travel date">
                        <button type="button" role="radio" aria-checked={customDate <= todayStr}
                          className={`trip-planner__seg ${customDate <= todayStr ? "is-active" : ""}`}
                          onClick={() => setCustomDate("")}>
                          Now
                        </button>
                        <button type="button" role="radio" aria-checked={customDate === tomorrowStr}
                          className={`trip-planner__seg ${customDate === tomorrowStr ? "is-active" : ""}`}
                          onClick={() => setCustomDate(tomorrowStr)}>
                          Tomorrow
                        </button>
                        <label className={`trip-planner__seg trip-planner__seg--date ${customDate > tomorrowStr ? "is-active" : ""}`}>
                          <CalendarDays size={15} aria-hidden="true" />
                          <span>{customDate > tomorrowStr ? formatTravelDate(customDate) : "Pick date"}</span>
                          {/* Invisible native date input over the segment, so tapping it opens the phone's date picker. */}
                          <input
                            type="date"
                            className="trip-planner__date-input"
                            aria-label="Pick a travel date"
                            value={customDate > todayStr ? customDate : todayStr}
                            min={todayStr}
                            max={maxDateStr}
                            onClick={(e) => { try { e.currentTarget.showPicker(); } catch { /* not supported */ } }}
                            onChange={(e) => setCustomDate(e.target.value > todayStr ? e.target.value : "")}
                          />
                        </label>
                      </div>

                      <button type="submit" className="trip-planner__submit" disabled={!customOrigin || !customDest}>
                        <Search size={17} strokeWidth={2.6} aria-hidden="true" />
                        {customDate > todayStr ? `Search buses for ${formatTravelDate(customDate)}` : "Search buses"}
                      </button>

                      {recentTrips.length > 0 && (
                        <div className="trip-planner__recent">
                          <span className="trip-planner__recent-label"><History size={13} aria-hidden="true" /> Recent</span>
                          <div className="trip-planner__recent-list">
                            {recentTrips.map((t) => (
                              <button
                                key={`${t.from}|${t.to}`}
                                type="button"
                                className="trip-planner__recent-chip"
                                onClick={() => { setCustomOrigin(t.from); setCustomDest(t.to); runSearch(t.from, t.to); }}
                              >
                                {t.from} → {t.to}
                              </button>
                            ))}
                          </div>
                        </div>
                      )}
                    </form>

                    {/* ── Student Welfare Initiative Disclaimer ── */}
                    <div className="welfare-disclaimer-card">
                      <span className="welfare-disclaimer__icon">ℹ️</span>
                      <p>
                        <strong>Disclaimer:</strong> The bus timings provided have been collected from the respective bus officials as a student welfare initiative. While every effort has been made to ensure accuracy, schedules may change without prior notice. Trendles Club and the Institute shall not be held responsible for any missed buses, delays, cancellations, or any inconvenience arising from reliance on this information.
                      </p>
                    </div>
                  </div>
                </div>
              )}

              {/* VIEW 2: BUS LIST PAGE */}
              {busView === "list" && (
                <div className="bus-list-page">
                  <div className="list-page-top" style={{ display: 'flex', flexWrap: 'nowrap', gap: '8px', overflow: 'hidden', alignItems: 'center' }}>
                    <button className="back-to-search-btn" onClick={goBackToSearch} style={{ whiteSpace: 'nowrap', padding: '6px 10px', fontSize: '13px', flexShrink: 0, display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <CornerUpLeft size={16} /> Search
                    </button>
                    <div className="current-route-badge dash__board-count" style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', fontSize: '13px', flexShrink: 1, minWidth: 0, padding: '4px 10px', background: 'var(--surface-2)', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border)' }}>
                      <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', display: 'block', fontWeight: 'bold' }}>
                        {travelDate
                          ? `${departures.filter(d => !d.isWeekendNoService).length} buses on ${formatTravelDate(travelDate)}`
                          : `${departures.filter(d => d.msLeft > -(5 * 60000)).length} buses today`}
                      </span>
                    </div>
                  </div>

                  {travelDate && (
                    <div className="planned-date-note">
                      Timetable for <strong>{formatTravelDate(travelDate)}</strong>. These are scheduled times, not live.
                      <button type="button" className="planned-date-note__today" onClick={() => setTravelDate("")}>
                        Show today
                      </button>
                    </div>
                  )}

                  {/* Next bus summary bar */}
                  {nextBus && (() => {
                    const ticketInfo = getTicketPriceInfo(nextBus);
                    // Activate slider only 30 mins before the bus, otherwise it stays parked (0)
                    const progress = Math.max(0, Math.min(100, 100 - (nextMsLeft / (30 * 60000)) * 100));
                    const isNight = now.getHours() < 6 || now.getHours() >= 18;
                    return (
                      <div className="dash__next-bar flip-container" style={{ position: "relative", minHeight: "80px", background: "transparent", padding: 0, color: "white", borderRadius: "var(--radius-md)" }}>
                        <div className="flipper" style={{ transform: isFlipping ? "rotateX(180deg)" : "rotateX(0deg)", transition: isFlipping ? "transform 0.6s cubic-bezier(0.4, 0, 0.2, 1)" : "none", animation: "none" }}>
                          {(() => {
                            const SliderFace = (
                              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "16px", background: "linear-gradient(135deg, var(--brand) 0%, var(--brand-dark) 100%)", borderBottom: "4px solid rgba(0,0,0,0.15)", borderRadius: "var(--radius-md)", width: "100%", height: "100%", boxSizing: "border-box" }}>
                                <div style={{ display: "flex", flexDirection: "column", gap: "12px", flex: 1, minWidth: 0, paddingRight: "100px", height: "100%", justifyContent: "center" }}>
                                  <div style={{ display: "flex", alignItems: "center", gap: "8px", flexWrap: "nowrap", overflowX: "auto", scrollbarWidth: "none", msOverflowStyle: "none" }}>
                                    <span className="dash__next-label" style={{ whiteSpace: "nowrap", opacity: 0.9, textTransform: "uppercase", fontSize: "11px", letterSpacing: "1px" }}>NEXT BUS</span>
                                    <span className="dash__next-op" style={{ fontSize: "16px", fontWeight: 700, whiteSpace: "nowrap", flexShrink: 0 }}>{nextBus.operator}</span>
                                  </div>
                                  {(!nextBus.isNextDay || nextMsLeft <= 30 * 60000) ? (
                                    <div className="dash__next-slider" style={{ position: "relative", width: "100%", height: "24px" }}>
                                      <div style={{ position: "absolute", bottom: "4px", left: 0, right: 0, height: "0px", borderBottom: "3px dashed rgba(255,255,255,0.3)" }} />
                                      <div style={{ position: "absolute", bottom: "4px", left: 0, width: `${progress}%`, height: "0px", borderBottom: "3px dashed #ffffff", transition: "width 1s linear" }} />
                                      <span style={{ position: "absolute", left: "15%", bottom: "8px", fontSize: "20px", opacity: progress >= 15 ? 1 : 0.7, transition: "opacity 0.3s", zIndex: 5, transform: "translateX(-50%)" }}>🌲</span>
                                      <span style={{ position: "absolute", left: "45%", bottom: "8px", fontSize: "20px", opacity: progress >= 45 ? 1 : 0.7, transition: "opacity 0.3s", zIndex: 5, transform: "translateX(-50%)" }}>🌲</span>
                                      <span style={{ position: "absolute", left: "80%", bottom: "8px", fontSize: "20px", opacity: progress >= 80 ? 1 : 0.7, transition: "opacity 0.3s", zIndex: 5, transform: "translateX(-50%)" }}>🌲</span>
                                      {currentWeather.isRain && (
                                        <>
                                          <style>{`@keyframes dropFall{0%{transform:translateY(-20px);opacity:0.8}100%{transform:translateY(40px);opacity:0}}`}</style>
                                          {[{l:'12%',d:'0s',dur:'0.9s'},{l:'28%',d:'0.3s',dur:'1.1s'},{l:'42%',d:'0.6s',dur:'0.8s'},{l:'60%',d:'0.1s',dur:'1.0s'},{l:'74%',d:'0.45s',dur:'0.95s'},{l:'88%',d:'0.7s',dur:'1.2s'}].map(({l,d,dur},i)=>(
                                            <span key={i} style={{position:'absolute',left:l,top:'0px',width:'10px',height:'14px',animation:`dropFall ${dur} linear infinite ${d}`,zIndex:6,color:'#93c5fd',pointerEvents:'none'}}>
                                              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M12 21a7 7 0 0 1-7-7c0-2.05 1.25-4.46 3.53-7.23A46.2 46.2 0 0 1 12 3a46.2 46.2 0 0 1 3.47 3.77C17.75 9.54 19 11.95 19 14a7 7 0 0 1-7 7Z"/></svg>
                                            </span>
                                          ))}
                                        </>
                                      )}
                                      <span style={{ position: "absolute", bottom: "0px", left: `calc(${progress}% - 12px)`, fontSize: "26px", filter: "drop-shadow(0 2px 2px rgba(0,0,0,0.3))", transition: "left 1s linear", zIndex: 10 }}>🚌</span>
                                    </div>
                                  ) : (
                                    <div style={{ position: "relative", width: "100%", height: "24px", display: "flex", alignItems: "center", justifyContent: "flex-start" }}>
                                      <span style={{ fontSize: "13px", color: "rgba(255,255,255,0.8)", fontStyle: "italic", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>Schedules completed for today.</span>
                                    </div>
                                  )}
                                </div>
                                <div className="dash__next-bar-right" style={{ display: "flex", flexDirection: "column", alignItems: "flex-end", justifyContent: "center", position: "absolute", right: "16px", top: "50%", transform: "translateY(-50%)", zIndex: 2 }}>
                                  <AnimatedWeather icon={weatherBanner?.icon || "PARTLY_CLOUDY_DAY"} color="rgba(255,255,255,0.9)" size={24} animate={true} />
                                  <span className="dash__next-time" style={{ fontSize: "28px", fontWeight: 800, lineHeight: "1", marginTop: "4px" }}>{nextBus.time}</span>
                                  <span className="dash__next-countdown" style={{ fontSize: "12px", opacity: 0.9, marginTop: "4px", display: "flex", alignItems: "center", gap: "4px", whiteSpace: "nowrap", color: "#fff" }}>
                                    <Clock size={14} color="#fff" /> {formatCountdown(nextMsLeft)}
                                  </span>
                                </div>
                              </div>
                            );

                            const FareFace = (
                              <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: "16px", padding: "16px", background: "linear-gradient(135deg, #ef4444 0%, #7f1d1d 100%)", borderBottom: "4px solid rgba(0,0,0,0.15)", borderRadius: "var(--radius-md)", width: "100%", height: "100%", boxSizing: "border-box" }}>
                                <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: "8px", flex: 1, minWidth: 0 }}>
                                  <span style={{ fontSize: "16px", fontWeight: 700, textTransform: "uppercase", letterSpacing: "1px", color: "#fff" }}>{nextBus.type === "ksrtc" ? "KSRTC" : "Private"} Bus</span>
                                  <div style={{ display: "flex", gap: "12px", flexWrap: "wrap", justifyContent: "center" }}>
                                    <span style={{ background: "rgba(255,255,255,0.2)", padding: "4px 10px", borderRadius: "20px", fontSize: "14px", fontWeight: 600, color: "#fff" }}>Fare: {ticketInfo.price}</span>
                                    {ticketInfo.note && <span style={{ background: "rgba(255,255,255,0.2)", padding: "4px 10px", borderRadius: "20px", fontSize: "14px", fontWeight: 600, color: "#fff" }}>{ticketInfo.note}</span>}
                                  </div>
                                </div>
                              </div>
                            );

                            const SundayFace = (
                              <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: "12px", padding: "16px", background: "linear-gradient(135deg, #ef4444 0%, #7f1d1d 100%)", borderBottom: "4px solid rgba(0,0,0,0.15)", borderRadius: "var(--radius-md)", width: "100%", height: "100%", boxSizing: "border-box" }}>
                                <AlertTriangle size={28} color="#fca5a5" style={{ flexShrink: 0 }} />
                                <div style={{ display: "flex", flexDirection: "column", gap: "4px" }}>
                                  <span style={{ fontSize: "14px", fontWeight: 700, color: "#fff" }}>Sunday Schedule Notice</span>
                                  <span style={{ fontSize: "12px", opacity: 0.9, color: "#fee2e2" }}>Sunday bus timings are uncertain. Verify with local enquiry.</span>
                                </div>
                              </div>
                            );

                            const faces = now.getDay() === 0
                              ? [SliderFace, FareFace, SundayFace]
                              : [SliderFace, FareFace];
                            const frontContent = faces[nextBusFace % faces.length];
                            const backContent = faces[(nextBusFace + 1) % faces.length];

                            return (
                              <>
                                <div style={{ position: "absolute", width: "100%", height: "100%", backfaceVisibility: "hidden", WebkitBackfaceVisibility: "hidden", transform: "rotateX(0deg)" }}>
                                  {frontContent}
                                </div>
                                <div style={{ position: "absolute", width: "100%", height: "100%", backfaceVisibility: "hidden", WebkitBackfaceVisibility: "hidden", transform: "rotateX(180deg)" }}>
                                  {backContent}
                                </div>
                              </>
                            );
                          })()}
                        </div>
                      </div>

                    );
                  })()}

                  {/* Bus card list */}
                  <div className="dash__board-wrap">
                    <div className="dash__board-head">
                      <span>Buses from <strong>{fromStop}</strong> to <strong>{toStop}</strong></span>
                    </div>
                    {fromStop === "Pala" && (
                      <div className="dash__boarding-filter">
                        <span className="dash__filter-label">Boarding from:</span>
                        {["All", "Kottaramattom", "KSRTC Depot", "Pala Town (KSRTC Private Stand)"].map(bf => (
                          <button
                            key={bf}
                            onClick={() => setBoardingFilter(bf)}
                            className={`dash__pill-btn ${boardingFilter === bf ? "is-active" : ""}`}
                          >
                            {bf === "Pala Town (KSRTC Private Stand)" ? "Pala Town" : bf}
                          </button>
                        ))}
                      </div>
                    )}
                    {departures.some((d) => d.twinCityNotice) && (
                      <AnimatedWarningBanner
                        className="dash__twincity-banner"
                        icon={<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{flexShrink:0}}><path stroke="none" d="M0 0h24v24H0z" fill="none"/><path d="M14 3v4a1 1 0 0 0 1 1h4"/><path d="M17 21h-10a2 2 0 0 1 -2 -2v-14a2 2 0 0 1 2 -2h7l5 5v11a2 2 0 0 1 -2 2"/><path d="M11 14h1v4h1"/><path d="M12 11h.01"/></svg>}
                        prefix="Neighbouring Hub Routing:"
                        text="Ernakulam & Vyttila are neighbouring transit hubs — Vyttila is a major sub-hub near Ernakulam. Buses marked 'Near by' stop at the adjacent hub."
                      />
                    )}
                    {departures.some((d) => d.isWeekendNoService) && [fromStop, toStop].includes("IIIT Kottayam Gate") && [fromStop, toStop].includes("Pala") && (
                      <AnimatedWarningBanner
                        overrideStyle={{ background: "#fef2f2", border: "1px solid #fecaca", color: "#991b1b", marginBottom: "12px", borderRadius: "8px" }}
                        icon={<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="icon icon-tabler icons-tabler-outline icon-tabler-bus-off" style={{ flexShrink: 0, marginTop: '2px' }}><path stroke="none" d="M0 0h24v24H0z" fill="none" /><path d="M4 17a2 2 0 1 0 4 0a2 2 0 1 0 -4 0" /><path d="M16.18 16.172a2 2 0 0 0 2.652 2.648" /><path d="M4 17h-2v-11a1 1 0 0 1 1 -1h2m4 0h8c2.761 0 5 3.134 5 7v5h-1m-5 0h-8" /><path d="M16 5l1.5 7h4.5" /><path d="M2 10h8m4 0h3" /><path d="M7 7v3" /><path d="M12 5v3" /><path d="M3 3l18 18" /></svg>}
                        prefix="Holiday Schedule:"
                        text="Direct KSRTC buses between IIITK Gate and Pala KSRTC Depot do not operate on Sundays and Second Saturdays."
                      />
                    )}
                    <ul className="dash__card-list" ref={listRef}>
                      {departures.map((dep, idx) => {
                        const bKey = `${fromStop}_${dep.time}_${dep.operator}`.toLowerCase();
                        return (
                          <BusCard
                            key={dep._key}
                            dep={{ ...dep, busKey: bKey }}
                            stopName={fromStop}
                            now={now}
                            user={user}
                            onOpenAuth={() => setIsAuthModalOpen(true)}
                            onUserRefresh={refreshUser}
                            index={idx}
                            starCount={starCounts[bKey] || 0}
                            myVoted={myStars[bKey] || false}
                            onStarToggle={handleStarToggle}
                            starLoading={starLoading[bKey] || false}
                          />
                        );
                      })}
                      {busesLoading ? (
                        <li className="dash__empty"><span>Loading buses…</span></li>
                      ) : busesError ? (
                        <li className="dash__empty" style={{ flexDirection: 'column', padding: '30px', textAlign: 'center' }}>
                          <div style={{ width: '120px', height: '120px', marginBottom: '10px' }}>
                            <DotLottieReact src="https://lottie.host/c785e1e6-f390-44c9-a682-e3d3cb4ee243/CV6eO6TlIs.lottie" autoplay loop />
                          </div>
                          <span style={{ fontSize: '16px', fontWeight: '500', color: 'var(--text-secondary)' }}>Please Retry later</span>
                        </li>
                      ) : departures.length === 0 ? (
                        <li className="dash__empty">
                          <span className="dash__empty-icon">—</span>
                          <span>No direct buses defined between this starting point and destination.</span>
                        </li>
                      ) : departures.filter((d) => d.msLeft > -(5 * 60000)).length === 0 ? (
                        <li className="dash__empty">
                          <span className="dash__empty-icon">—</span>
                          <span>No more buses today on this route. First bus tomorrow at{" "}
                            <strong>{departures[0]?.time}</strong>.</span>
                        </li>
                      ) : null}
                    </ul>
                  </div>
                </div>
              )}
            </>
          )}

          {/* ── Profile Section ── */}
          {activeSection === "profile" && (
            <ProfileSection
              user={user}
              onOpenAuth={() => setIsAuthModalOpen(true)}
            />
          )}

          {showSupport && <SupportModal user={user} onClose={() => setShowSupport(false)} />}

          {/* ── Auth Modal ── */}
          {isAuthModalOpen && (
            <AuthModal
              isOpen={isAuthModalOpen}
              message={authModalMsg}
              onClose={() => {
                setIsAuthModalOpen(false);
                setAuthModalMsg("");
              }}
              onAuthSuccess={(u) => {
                setUser(u);
                refreshUser();
                subscribeUserToPush(u.token);
              }}
            />
          )}

          {/* ── Footer ── */}
          <footer className="dash__footer">
            <div className="dash__footer-content">
              <div className="dash__footer-logos">
                <img src={isDark ? "/Trendles-dark-text-alt.png" : "/trendles_logo.png"} alt="Trendles" className="footer-logo--trendles" />
                <span className="footer-logo-sep">✕</span>
                <img src={isDark ? "/iiitkottayam_logo_white.PNG" : "/iiitk_logo.png"} alt="IIIT Kottayam" className="footer-logo--iiitk" />
              </div>
              <div className="dash__footer-info">
                <span className="dash__footer-tagline"><strong>Transpo</strong> · Smart Campus Mobility for IIIT Kottayam</span>
                <span className="dash__footer-sub">Community-maintained real-time transit schedules</span>
              </div>
            </div>
          </footer>
          <div style={{
            textAlign: "center",
            padding: "10px",
            fontSize: "13px",
            color: "#64748b",
            background: "#f8fafc",
            borderTop: "1px solid #e2e8f0"
          }}>
            <p style={{ margin: "0 0 4px 0" }}>Developed by - <strong>Waseem Irfan</strong></p>
            <p style={{ margin: "0 0 4px 0" }}>Powered By - <strong>Team Trendles</strong></p>
            <p style={{ margin: 0, fontSize: "11px", opacity: 0.7 }}>All rights reserved. Copyright © 2026</p>
          </div>

        </>
      )}
      <TermsModal isOpen={showTerms} onClose={() => setShowTerms(false)} />
    </div>
  );
}
