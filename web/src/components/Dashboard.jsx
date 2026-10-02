import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { DotLottieReact } from '@lottiefiles/dotlottie-react';
import { DotLottie } from '@lottiefiles/dotlottie-web';
import { User, Settings, Command, Building2, Users, UserPlus, Layers, MessageCircle, HelpCircle, LogOut, Moon, Sun, ChevronDown, Check, CornerUpLeft, Clock } from "lucide-react";
import { AutoSection, CabSection } from "./AutoCabSection";
import { CommunitySection } from "./CommunitySection";
import AuthModal from "./AuthModal";
import { subscribeUserToPush } from "../pushService";
import TermsModal from "./TermsModal";
import { ProfileSection } from "./Profile";
import ReactAnimatedWeather from 'react-animated-weather';
import "./Dashboard.css";

const AnimatedWeather = ReactAnimatedWeather.default ? ReactAnimatedWeather.default : ReactAnimatedWeather;

// ── Fast Dark Mode Toggle ──────────────────────────────────────────
function ThemeToggle({ isDark, onToggle }) {
  return (
    <button
      onClick={onToggle}
      title={isDark ? "Switch to Light Mode" : "Switch to Dark Mode"}
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        width: '42px',
        height: '42px',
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
      {isDark ? <Moon size={22} strokeWidth={2.5} /> : <Sun size={22} strokeWidth={2.5} />}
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

function ProfileDropdown({ user, isDark, toggleDark, onLogout, onClose, onProfileClick }) {
  const [activeTheme, setActiveTheme] = useState(isDark ? 'dark' : 'light');

  return (
    <div className="untitled-dropdown-menu">
      <div className="untitled-dropdown-header">
        <p className="untitled-dropdown-title">{user?.is_admin ? "Admin Account" : "Campus Account"}</p>
        <p className="untitled-dropdown-subtitle">{user?.email || `${user?.roll_number}@iiitkottayam.ac.in`}</p>
      </div>

      <div className="untitled-dropdown-section">
        <button className="untitled-dropdown-item" onClick={(e) => { e.stopPropagation(); onProfileClick(e); }}>
          <User size={16} className="untitled-dropdown-icon" /> View profile <span className="untitled-addon">⌘K→P</span>
        </button>
      </div>

      <div className="untitled-dropdown-section">
        <button className="untitled-dropdown-item" onClick={(e) => e.stopPropagation()}>
          <HelpCircle size={16} className="untitled-dropdown-icon" /> Support
        </button>
      </div>



      <div className="untitled-dropdown-section">
        <button className="untitled-dropdown-item" onClick={(e) => { e.stopPropagation(); onClose(); onLogout(e); }}>
          <LogOut size={16} className="untitled-dropdown-icon" /> Sign out
        </button>
      </div>

      <div className="untitled-dropdown-footer">
        <span>© Transpo IIITK</span>
        <span>v2.0.1</span>
      </div>
    </div>
  );
}

function getTicketPriceInfo(bus, activeStopName = "") {
  const dest = (bus.destination || "").toLowerCase();
  const note = (bus.note || "").toLowerCase();
  const activeStop = activeStopName.toLowerCase();

  const isPala = activeStop.includes("pala");
  const goesToTarget = dest.includes("valavoor") || dest.includes("nechi") || note.includes("valavoor") || note.includes("nechi");

  const goesToGate = dest.includes("gate") || note.includes("gate");
  const isGate = activeStop.includes("gate");

  const isTargetStop = activeStop.includes("valavoor") || activeStop.includes("nechi");
  const goesToPala = dest.includes("pala") || note.includes("pala");

  const isEligibleRoute = (isPala && goesToTarget) || (isTargetStop && goesToPala);
  const isGateRoute = (isPala && goesToGate) || (isGate && goesToPala);

  const womenNote = (bus.type === "ksrtc" && (bus.busClass === "LS" || !bus.busClass)) ? "Free for Women" : null;

  if (bus.fare) {
    return { price: `₹${bus.fare}`, note: womenNote };
  }

  if (isGateRoute) {
    return { price: "₹18", note: womenNote };
  }

  if (!isEligibleRoute) {
    return { price: "Check fare", note: womenNote };
  }

  if (bus.type === "private") return { price: "₹15", note: null };
  if (bus.busClass === "LS" || !bus.busClass) return { price: "₹15", note: womenNote };
  if (bus.busClass === "FP") return { price: "₹18", note: null };
  if (bus.busClass === "SF" || bus.busClass === "SP") return { price: "₹19", note: null };
  return { price: "₹15", note: null };
}

const normOp = op => (op || "").toLowerCase().replace(/[^a-z0-9]/g, '');

const getTripEta = (operator, stopName, time, targetDest, trips) => {
  if (!trips || !trips.length) return null;
  const sLower = stopName.toLowerCase();
  const opLower = normOp(operator);

  const matches = trips.filter(r => r.stop && r.stop.toLowerCase().trim() === sLower && normOp(r.operator) === opLower);
  let bestMatch = null;
  let minDiff = 999;
  for (const r of matches) {
    if (!r.arrival_time) continue;
    const [h1, m1] = r.arrival_time.split(':').map(Number);
    const [h2, m2] = time.split(':').map(Number);
    const diff = Math.abs((h1 * 60 + m1) - (h2 * 60 + m2));
    if (diff < minDiff) {
      minDiff = diff;
      bestMatch = r;
    }
  }

  if (bestMatch && minDiff <= 15) {
    const tid = bestMatch.trip_id;
    const destMatches = trips.filter(r => r.trip_id === tid && r.stop && r.stop.toLowerCase().includes(targetDest.toLowerCase()));
    if (destMatches.length > 0) {
      return destMatches[0].arrival_time;
    }
  }
  return null;
};

function resolveDepartures(stop, now, destFilter, tripsFullData) {
  return stop.departures
    .filter((dep) => {
      if (!destFilter || destFilter === "ALL") return true;
      const dest = dep.destination.toLowerCase();
      const note = (dep.note || "").toLowerCase();
      const f = destFilter.toLowerCase().trim();

      // Precise matching via full trip data (if available)
      if (tripsFullData && tripsFullData.length > 0) {
        const normOp = (op) => (op || "").toLowerCase().replace(/['.]/g, '').trim();
        const opLower = normOp(dep.operator);
        const sLower = (stop.name || stop.id || "").toLowerCase().trim();
        
        // Twin cities target aliases
        const aliases = [f];
        if (f.includes("ernakulam")) aliases.push("vyt");
        if (f.includes("vyt")) aliases.push("ernakulam");
        if (f.includes("gate") || f.includes("iiit")) aliases.push("iiit");
        if (f.includes("angamaly") || f.includes("airport")) { aliases.push("angamaly"); aliases.push("airport"); }
        if (f.includes("pala")) { aliases.push("pala"); } // just for safety

        // 1. Find the trip for this departure
        const matchedTrip = tripsFullData.find(t => 
          (t.stop || "").toLowerCase().trim().includes(sLower.split(' ')[0]) && 
          t.arrival_time === dep.time && 
          normOp(t.operator) === opLower
        );

        if (matchedTrip && matchedTrip.trip_id) {
          const tripStops = tripsFullData.filter(t => t.trip_id === matchedTrip.trip_id);
          const currentIndex = tripStops.findIndex(t => t === matchedTrip);
          if (currentIndex !== -1) {
            // 2. Check if the target destination appears AFTER the current stop
            for (let i = currentIndex + 1; i < tripStops.length; i++) {
              const tsName = (tripStops[i].stop || "").toLowerCase();
              if (aliases.some(alias => tsName.includes(alias))) return true;
            }
          }
        }
      }

      // Legacy Heuristics - Direct destination matching
      if (dest === f) return true;
      if (f.includes("valavoor") && dest.includes("valavoor")) return true;
      if (f.includes("nechi") && dest.includes("nechi")) return true;
      if (f.includes("rama") && dest.includes("rama")) return true;
      if (f.includes("kooth") && dest.includes("kooth")) return true;
      if (f.includes("pala") && dest.includes("pala")) return true;
      if ((f.includes("gate") || f.includes("iiit")) && (dest.includes("gate") || dest.includes("iiit") || note.includes("iiit") || note.includes("gate"))) return true;
      if (dest.includes(f)) return true;

      // Twin cities check: Ernakulam & Vyttila
      if (f.includes("ernakulam") && dest.includes("vyt")) return true;
      if (f.includes("vyt") && dest.includes("ernakulam")) return true;

      // Angamaly / Airport search check
      if ((f.includes("angamaly") || f.includes("airport")) && (dest.includes("angamaly") || dest.includes("airport") || note.includes("angamaly") || note.includes("airport"))) {
        return true;
      }

      // Strictly check onward routes in note ("via" or "to"), NEVER origins ("from")
      if (note.includes("via " + f) || note.includes("to " + f)) return true;

      // Implicit flow map: Koothattukulam <-> Ramapuram <-> Nechiphuzhoor <-> Pala
      // Any bus via Nechiphuzhoor also passes through Ramapuram and Koothattukulam
      const hasNechi = note.includes("via nechi") || note.includes("to nechi") || dest.includes("nechi");
      const hasRama = note.includes("via rama") || note.includes("to rama") || dest.includes("rama");
      const hasKooth = note.includes("via kooth") || note.includes("to kooth") || dest.includes("kooth");
      
      const isNorthBoundFromPala = stop.id === "pala" && ['ernakulam', 'vyttila', 'koothattukulam', 'piravom', 'uzhavoor', 'vyt', 'guruvayoor', 'high court', 'kozhikode', 'thrissur', 'palakkad', 'kannur', 'vaikom', 'airport', 'angamaly', 'sultan batheri', 'thamarassery'].some(d => dest.includes(d) || note.includes(d));

      if (f.includes("nechi") && (hasNechi || hasRama || hasKooth || isNorthBoundFromPala)) return true;
      if (f.includes("rama") && (hasNechi || hasRama || hasKooth || isNorthBoundFromPala)) return true;
      if (f.includes("kooth") && (hasNechi || hasRama || hasKooth || isNorthBoundFromPala)) return true;

      if (f.includes("valavoor") && (
        note.includes("via valavoor") || note.includes("to valavoor") || dest.includes("valavoor") || isNorthBoundFromPala
      )) return true;
      if (f.includes("pala") && (note.includes("via pala") || note.includes("to pala"))) return true;

      // Twin cities in onward route notes
      if (f.includes("ernakulam") && (note.includes("via vyt") || note.includes("to vyt"))) return true;
      if (f.includes("vyt") && (note.includes("via ernakulam") || note.includes("to ernakulam"))) return true;

      return false;
    })
    .map((dep, idx) => {
      const [h, m] = dep.time.split(":").map(Number);
      const depAt = new Date(now);
      depAt.setHours(h, m, 0, 0);

      const isNextDay = depAt.getTime() < now.getTime() - (5 * 60000); // 5 min retention after scheduled departure
      if (isNextDay) depAt.setDate(depAt.getDate() + 1);

      const msLeft = depAt.getTime() - now.getTime();
      const ksrtcAt = stop.journeyMinsToKSRTC
        ? addMinutes(depAt, stop.journeyMinsToKSRTC)
        : null;
      // KSRTC buses do not go to Kottaramattam private stand
      const kottaraAt =
        ksrtcAt && stop.journeyMinsToKottaramattam && dep.type !== "ksrtc"
          ? addMinutes(ksrtcAt, stop.journeyMinsToKottaramattam)
          : null;

      // Calculate twin city notice if applicable
      let twinCityNotice = null;
      if (destFilter && destFilter !== "ALL") {
        const f = destFilter.toLowerCase().trim();
        const dest = dep.destination.toLowerCase();
        const note = (dep.note || "").toLowerCase();
        const isErnSearch = f.includes("ernakulam");
        const isVytSearch = f.includes("vyt");
        const isErnBus = dest.includes("ernakulam") || note.includes("to ernakulam") || note.includes("via ernakulam");
        const isVytBus = dest.includes("vyt") || note.includes("to vyt") || note.includes("via vyt");

        if (isErnSearch && isVytBus && !isErnBus) {
          twinCityNotice = "Near by: Vyttila (Twin City to Ernakulam)";
        } else if (isVytSearch && isErnBus && !isVytBus) {
          twinCityNotice = "Near by: Ernakulam (Twin City to Vyttila)";
        }
      }

      const isWeekend = now.getDay() === 0 || now.getDay() === 6;
      const isWeekendNoService = Boolean(dep.noWeekends && isWeekend);

      let searchDest = null;
      let searchETA = null;
      if (destFilter && destFilter !== "ALL") {
        const f = destFilter.toLowerCase().trim();

        // Use tripsFullData primarily
        const t = dep.time;
        const op = dep.operator;
        const sn = stop.name;

        if (f.includes("rama")) searchDest = "Ramapuram";
        else if (f.includes("nechi")) searchDest = "Nechiphuzhoor";
        else if (f.includes("kooth")) searchDest = "Koothattukulam";
        else if (f.includes("valavoor")) searchDest = "Valavoor";
        else if (f.includes("vyt")) searchDest = "Vyttila Hub";
        else if (f.includes("ernakulam")) searchDest = "Ernakulam";
        else if (f.includes("thrissur")) searchDest = "Thrissur";
        else if (f.includes("kozhikode")) searchDest = "Kozhikode";
        else if (f.includes("pala")) searchDest = "Pala";

        if (searchDest) {
          const eta = getTripEta(op, sn, t, searchDest, tripsFullData);
          if (eta) {
            searchETA = eta;
          } else {
            // Fallbacks if tripsFullData doesn't match
            if (searchDest === "Ramapuram") {
              if (stop.id === "nechiphuzhoor") { const rAt = new Date(depAt); rAt.setMinutes(rAt.getMinutes() + 15); searchETA = formatTime(rAt); }
              else if (stop.id === "pala") { const rAt = new Date(depAt); rAt.setMinutes(rAt.getMinutes() + 25); searchETA = formatTime(rAt); }
            } else if (searchDest === "Nechiphuzhoor") {
              if (stop.id === "pala") { const nAt = new Date(depAt); nAt.setMinutes(nAt.getMinutes() + 10); searchETA = formatTime(nAt); }
            } else if (searchDest === "Valavoor") {
              if (stop.id === "pala") { const vAt = new Date(depAt); vAt.setMinutes(vAt.getMinutes() + 15); searchETA = formatTime(vAt); }
            }
          }
        }
      }

      return {
        ...dep,
        _key: `${dep.time}-${dep.operator}-${idx}`,
        depAt,
        msLeft,
        isNextDay,
        ksrtcETA: ksrtcAt ? formatTime(ksrtcAt) : null,
        kottaraETA: kottaraAt ? formatTime(kottaraAt) : (dep.kottaraETA || null),
        nechiETA: dep.nechiETA || null,
        ramapuramETA: dep.ramapuramETA || null,
        koothattukulamETA: dep.koothETA || null,
        twinCityNotice,
        isWeekendNoService,
        searchDest: (searchDest && searchDest.toLowerCase() !== dep.destination.toLowerCase()) ? searchDest : null,
        searchETA
      };
    })
    .sort((a, b) => a.msLeft - b.msLeft);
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
          submitted_by: user ? user.roll_number : null,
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

  const handleRouteMapClick = async () => {
    setShowRouteMap(true);
    if (routeMapData) return;
    setRouteMapLoading(true);
    try {
      const url = `${API_BASE}/trips_full/match?operator=${encodeURIComponent(dep.operator)}&stop=${encodeURIComponent(stopName)}&time=${encodeURIComponent(dep.time)}&dest=${encodeURIComponent(dep.destination)}`;
      const res = await fetch(url);
      const data = await res.json();
      setRouteMapData(data);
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
              <span className="bus-card__twincity-pill" title="Ernakulam and Vyttila are twin cities">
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

          {(dep.ksrtcETA || dep.kottaraETA || dep.ramapuramETA || dep.nechiETA || dep.koothattukulamETA) && (
            <div className="bus-card__bottom-row">
              <div className="bus-card__milestones">
                {dep.koothattukulamETA && (
                  <span className="milestone-pill">
                    <span className="milestone-label">Koothattukulam:</span>
                    <span className="milestone-time">{dep.koothattukulamETA}</span>
                  </span>
                )}
                {dep.ramapuramETA && (
                  <span className="milestone-pill">
                    <span className="milestone-label">Ramapuram:</span>
                    <span className="milestone-time">{dep.ramapuramETA}</span>
                  </span>
                )}
                {dep.nechiETA && (
                  <span className="milestone-pill">
                    <span className="milestone-label">Nechiphuzhoor:</span>
                    <span className="milestone-time">{dep.nechiETA}</span>
                  </span>
                )}
                {dep.ksrtcETA && (
                  <span className="milestone-pill">
                    <span className="milestone-label">{isPrivate ? "Pala Town Stand" : "Pala KSRTC Stand"}</span>
                    <span className="milestone-time">{dep.ksrtcETA}</span>
                  </span>
                )}
                {dep.kottaraETA && (
                  <>
                    <span className="milestone-arrow" style={{ fontSize: "11px", fontWeight: "bold", color: "#94a3b8", margin: "0 4px" }}>TO</span>
                    <span className="milestone-pill milestone-pill--dest">
                      <span className="milestone-label">Kottaramattam</span>
                      <span className="milestone-time">{dep.kottaraETA}</span>
                    </span>
                  </>
                )}
              </div>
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
            <span className="bus-card__status bus-card__no-service">
              🚫 No Service on Weekends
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
                        {formatCountdown(msLeft)}
                      </span>
                    </div>
                    <div className="card-flip-back">
                      <span className="bus-card__countdown" style={{ color: 'var(--brand)', fontSize: '12.5px', fontWeight: '700' }}>
                        {dep.searchDest} (~{dep.searchETA})
                      </span>
                    </div>
                  </div>
                </div>
              ) : (
                <span className={`bus-card__countdown bus-card__countdown--${status.tone}`}>
                  {formatCountdown(msLeft)}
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

  useEffect(() => {
    fetch(`${API_BASE}/trips_full`)
      .then(res => res.json())
      .then(data => setTripsFullData(data))
      .catch(() => { });

    fetch(`${API_BASE}/stops`)
      .then(res => res.json())
      .then(data => {
        setSTOPS(data || []);
        setStopsLoading(false);
      })
      .catch(() => setStopsLoading(false));
  }, []);

  const { isDark, toggle: toggleDark } = useDarkMode();
  const [now, setNow] = useState(new Date());

  const [activeSection, setActiveSection] = useState("buses");
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);
  const [authModalMsg, setAuthModalMsg] = useState("");
  const [showLogoutMenu, setShowLogoutMenu] = useState(false);
  const [ksrtcData, setKsrtcData] = useState([]);
  const [tripsFullData, setTripsFullData] = useState([]);
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem("transpo_user");
      if (!saved) return null;
      const parsed = JSON.parse(saved);
      if (parsed && parsed.full_name === "Student Contributor") {
        parsed.full_name = parsed.username || parsed.roll_number || "Contributor";
        localStorage.setItem("transpo_user", JSON.stringify(parsed));
      }
      return parsed;
    } catch {
      return null;
    }
  });

  const refreshUser = async () => {
    if (!user || !user.roll_number || !user.token) return;
    try {
      const res = await fetch(`${API_BASE}/users/${user.roll_number}`, {
        headers: { "Authorization": `Bearer ${user.token}` }
      });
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
  }, [user?.roll_number]);

  // Bus routing & view state
  const [busView, setBusView] = useState("base");
  const [activeStopId, setActiveStopId] = useState("nechiphuzhoor");
  const [destFilter, setDestFilter] = useState("Pala");
  const [boardingFilter, setBoardingFilter] = useState("All");
  const [routeLabel, setRouteLabel] = useState("Nechiphuzhoor to Pala");

  // Custom search inputs
  const [customOrigin, setCustomOrigin] = useState("");
  const [customDest, setCustomDest] = useState("");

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
        body: JSON.stringify({ bus_key: key, roll_number: user.roll_number }),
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

  useEffect(() => {
    if (listRef.current) listRef.current.scrollTop = 0;
  }, [activeStopId, busView]);

  useEffect(() => {
    if (activeStopId === "ernakulam") {
      fetch(`${API_BASE}/ksrtc/schedule?source=Ernakulam&destination=Pala`, { signal: AbortSignal.timeout(6000) })
        .then((r) => r.json())
        .then((data) => {
          if (data && data.buses) setKsrtcData(data.buses);
        })
        .catch(console.error);
    }
  }, [activeStopId]);

  const activeStop = (STOPS && STOPS.length > 0) ? (STOPS.find((s) => s.id === activeStopId) || STOPS[0]) : null;

  const departures = useMemo(
    () => {
      if (!activeStop) return [];
      // Inject dynamically fetched KSRTC data if Ernakulam is selected
      const stopData = activeStop.id === "ernakulam" ? { ...activeStop, departures: ksrtcData } : activeStop;

      let deps = resolveDepartures(stopData, now, destFilter, tripsFullData);
      if (activeStop.id === "pala" && boardingFilter !== "All") {
        deps = deps.filter(dep => {
          const note = (dep.note || "").toLowerCase();
          if (boardingFilter === "Kottaramattom") {
            return note.includes("kottaramattam") || dep.type === "private";
          }
          if (boardingFilter === "KSRTC Depot") {
            return note.includes("depot") || (dep.type === "ksrtc" && !note.includes("kottaramattam"));
          }
          if (boardingFilter === "Pala Town (KSRTC Private Stand)") {
            return note.includes("private stand") || dep.type === "private";
          }
          return true;
        });
      }
      return deps;
    },
    [activeStop, ksrtcData, now, destFilter, boardingFilter]
  );

  const nextBus = departures.find((d) => d.msLeft >= -60000 && !d.isWeekendNoService);
  const nextMsLeft = nextBus ? Math.max(0, nextBus.msLeft) : null;

  const selectQuickRoute = (stopId, filter, label) => {
    setActiveStopId(stopId);
    setDestFilter(filter);
    setBoardingFilter("All");
    setRouteLabel(label);
    setBusView("list");
  };

  const mapOriginToId = (origStr) => {
    const o = origStr.toLowerCase().trim();
    if (o.includes("nechi")) return "nechiphuzhoor";
    if (o.includes("rama")) return "ramapuram";
    if (o.includes("kooth")) return "koothattukulam";
    if (o.includes("valavoor")) return "valavoor";
    if (o.includes("gate") || o.includes("iiit")) return "iiit_kottayam_gate";
    if (o.includes("pala") || o.includes("palai")) return "pala";
    if (o.includes("ernakulam")) return "ernakulam";
    if (o.includes("vyttila") || o.includes("vytilla")) return "vyttila";
    // Fallback search
    const found = STOPS.find(s => s.name.toLowerCase() === o || s.short.toLowerCase() === o || s.id === o);
    if (found) return found.id;
    return "pala"; // default
  };

  const handleCustomSearch = (e) => {
    e.preventDefault();
    const targetStopId = mapOriginToId(customOrigin);

    setActiveStopId(targetStopId);
    setDestFilter(customDest.trim());
    setBoardingFilter("All");
    setRouteLabel(`${customOrigin} → ${customDest}`);
    setBusView("list");
  };

  const originOptions = useMemo(() => {
    return STOPS.map(s => s.name).sort();
  }, [STOPS]);

  const handleSwap = () => {
    const temp = customOrigin;
    setCustomOrigin(customDest);
    setCustomDest(temp);
  };

  const availableDestinations = useMemo(() => {
    if (!customOrigin) return STOPS.map(s => s.name).sort();
    
    const allNames = STOPS.map(s => s.name).filter(name => name.toLowerCase() !== customOrigin.toLowerCase().trim()).sort();
    if (!tripsFullData || tripsFullData.length === 0) return allNames;

    const sLower = customOrigin.toLowerCase().trim().split(' ')[0];
    const reachableStops = new Set();
    
    // Group by trip_id (tripsFullData is already sorted chronologically by script)
    const tripsById = {};
    for (const t of tripsFullData) {
      if (!tripsById[t.trip_id]) tripsById[t.trip_id] = [];
      tripsById[t.trip_id].push(t);
    }

    for (const tid in tripsById) {
      const stops = tripsById[tid];
      const idx = stops.findIndex(t => (t.stop || "").toLowerCase().trim().includes(sLower));
      if (idx !== -1) {
        // Collect all stops that come AFTER the selected origin in this trip
        for (let i = idx + 1; i < stops.length; i++) {
           reachableStops.add((stops[i].stop || "").trim());
        }
      }
    }
    
    if (reachableStops.size === 0) return allNames;

    // Filter to only those that exist in our STOPS array to ensure clean names
    const validNames = STOPS.map(s => s.name);
    return Array.from(reachableStops)
      .map(stopName => validNames.find(n => n.toLowerCase() === stopName.toLowerCase()) || stopName)
      .filter(name => name.toLowerCase() !== customOrigin.toLowerCase().trim())
      .sort();
  }, [customOrigin, STOPS, tripsFullData]);

  const quickRoutes = [
    { id: "nechiphuzhoor", filter: "Pala", label: "Nechiphuzhoor to Pala", title: "Nechiphuzhoor → Pala", sub: "Private & KSRTC", img: "/nechiphuzhoor.jpg", alt: "Nechiphuzhoor Stop" },
    { id: "valavoor", filter: "Pala", label: "Valavoor to Pala", title: "Valavoor → Pala", sub: "Via Kottaramattam", img: "/valavoor.jpg", alt: "Valavoor Stop" },
    { id: "pala", filter: "Valavoor", label: "Pala to Valavoor", title: "Pala → Valavoor", sub: "Campus Return Buses", img: "/pala.png", alt: "Pala Town" },
    { id: "pala", filter: "Nechiphuzhoor", label: "Pala to Nechiphuzhoor", title: "Pala → Nechiphuzhoor", sub: "Hostel Junction", img: "/kottaramattom.png", alt: "Pala Town" },
    { id: "pala", filter: "IIITK Gate", label: "Pala to IIITK Gate", title: "Pala → IIITK Gate", sub: "Direct KSRTC Service", img: "/ksrtc.jpeg", alt: "Pala KSRTC Depot", highlight: true },
    { id: "iiit_kottayam_gate", filter: "Pala", label: "IIITK Gate to Pala", title: "IIITK Gate → Pala", sub: "Direct KSRTC Service", img: "/gate.jpg", alt: "IIITK Campus Gate", highlight: true },
  ].filter((qr) => {
    const s = STOPS.find((st) => st.id === qr.id);
    return s && resolveDepartures(s, now, qr.filter, tripsFullData).length > 0;
  });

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
              <div className="dash__header-clock" aria-live="polite">
                <span className="dash__clock-dot"></span>
                {formatClock(now)}
              </div>
              <div className="dash__header-controls">
                <ThemeToggle isDark={isDark} onToggle={toggleDark} />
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
              </div>
            </div>
          </header>

          {/* ── Sunday Irregular Schedule Disclaimer Banner ── */}
          {now.getDay() === 0 && (
            <div className="sunday-disclaimer-banner" role="alert">
              <div className="sunday-banner__inner">
                <span className="sunday-banner__icon">⚠️</span>
                <span className="sunday-banner__text">
                  <strong>Sunday Schedule Notice:</strong> Sunday bus timings are uncertain and bus frequency will be less. Please verify with local enquiry.
                </span>
              </div>
            </div>
          )}

          {/* ── Weather / Flood Alert Banner ── */}
          {weatherBanner && !weatherDismissed && (
            <div className={`weather-banner weather-banner--${weatherBanner.level}`} role="alert">
              <div className="weather-banner__inner">
                <AnimatedWeather
                  icon={weatherBanner.icon || 'RAIN'}
                  color={
                    weatherBanner.level === 'red'
                      ? (isDark ? '#fca5a5' : '#b91c1c')
                      : weatherBanner.level === 'orange'
                        ? (isDark ? '#fdba74' : '#c2410c')
                        : (isDark ? '#93c5fd' : '#1d4ed8')
                  }
                  size={32}
                  animate={true}
                />
                <span className="weather-banner__text">
                  <strong>{weatherBanner.label}</strong> · Buses may be delayed. Plan ahead.
                </span>
                <button className="weather-banner__close" onClick={() => setWeatherDismissed(true)} title="Dismiss">✕</button>
              </div>
            </div>
          )}

          {/* ── Top-level Service Sections Navigation ── */}
          <nav className="dash__section-nav" aria-label="Main service section">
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
                              onClick={() => selectQuickRoute(qr.id, qr.filter, qr.label)}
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
                    <form className="custom-search-form" onSubmit={handleCustomSearch}>
                      <div className="search-header">
                        <span>Wanna go somewhere else?</span>
                      </div>
                      <div className="search-inputs-row">
                        <div className="input-group">
                          <label>From (Departure)</label>
                          <CustomDropdown
                            value={customOrigin}
                            onChange={setCustomOrigin}
                            options={originOptions}
                            placeholder="Select departure stop..."
                          />
                        </div>

                        <div className="swap-btn-wrap">
                          <button type="button" className="swap-btn" onClick={handleSwap} title="Swap stops" aria-label="Swap departure and destination">
                            ⇆
                          </button>
                        </div>

                        <div className="input-group">
                          <label>To (Destination)</label>
                          <CustomDropdown
                            value={customDest}
                            onChange={setCustomDest}
                            options={availableDestinations}
                            placeholder="Select destination stop..."
                            disabled={availableDestinations.length === 0}
                          />
                        </div>
                      </div>

                      <button type="submit" className="search-submit-btn">
                        Search Bus Timings
                      </button>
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
                    <button className="back-to-search-btn" onClick={() => setBusView("base")} style={{ whiteSpace: 'nowrap', padding: '6px 10px', fontSize: '13px', flexShrink: 0, display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <CornerUpLeft size={16} /> Search
                    </button>
                    <div className="current-route-badge" style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', fontSize: '13px', flexShrink: 1, minWidth: 0 }}>
                      <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', display: 'block' }}>Now Showing: <strong>{routeLabel}</strong></span>
                    </div>
                  </div>

                  {/* Next bus summary bar */}
                  {nextBus && (() => {
                    const ticketInfo = getTicketPriceInfo(nextBus, activeStop.name);
                    // Activate slider only 30 mins before the bus, otherwise it stays parked (0)
                    const progress = Math.max(0, Math.min(100, 100 - (nextMsLeft / (30 * 60000)) * 100));
                    const isNight = now.getHours() < 6 || now.getHours() >= 18;
                    return (
                      <div className="dash__next-bar flip-container" style={{ position: "relative", minHeight: "80px", background: "transparent", padding: 0, color: "white", borderRadius: "var(--radius-md)" }}>
                        <div className="flipper">
                          {/* --- FRONT SIDE --- */}
                          <div className="front" style={{ display: "flex", alignItems: "center", justifyContent: "space-between", background: "linear-gradient(135deg, var(--brand) 0%, var(--brand-dark) 100%)", borderBottom: "4px solid rgba(0,0,0,0.15)", padding: "16px", borderRadius: "var(--radius-md)", width: "100%", height: "100%", backfaceVisibility: "hidden", position: "absolute", top: 0, left: 0, zIndex: 2, boxSizing: "border-box" }}>
                            {/* Left Section (Text + Slider) */}
                            <div style={{ display: "flex", flexDirection: "column", gap: "12px", flex: 1, minWidth: 0, paddingRight: "100px", height: "100%", justifyContent: "center" }}>
                              {/* Top: 1-line Text */}
                              <div style={{ display: "flex", alignItems: "center", gap: "8px", flexWrap: "nowrap", overflowX: "auto", scrollbarWidth: "none", msOverflowStyle: "none" }}>
                                <span className="dash__next-label" style={{ whiteSpace: "nowrap", opacity: 0.9, textTransform: "uppercase", fontSize: "11px", letterSpacing: "1px" }}>NEXT BUS</span>
                                <span className="dash__next-op" style={{ fontSize: "16px", fontWeight: 700, whiteSpace: "nowrap", flexShrink: 0 }}>{nextBus.operator}</span>
                              </div>

                              {/* Bottom: Moving Slider */}
                              {(!nextBus.isNextDay || nextMsLeft <= 30 * 60000) ? (
                                <div className="dash__next-slider" style={{ position: "relative", width: "100%", height: "24px" }}>
                                  {/* Background track (grey/disabled) */}
                                  <div style={{ position: "absolute", bottom: "4px", left: 0, right: 0, height: "0px", borderBottom: "3px dashed rgba(255,255,255,0.3)" }} />
                                  {/* Filled track (white/passed) */}
                                  <div style={{ position: "absolute", bottom: "4px", left: 0, width: `${progress}%`, height: "0px", borderBottom: "3px dashed #ffffff", transition: "width 1s linear" }} />

                                  <span style={{ position: "absolute", left: "15%", bottom: "8px", fontSize: "20px", opacity: progress >= 15 ? 1 : 0.7, transition: "opacity 0.3s", zIndex: 5, transform: "translateX(-50%)" }}>🌲</span>
                                  <span style={{ position: "absolute", left: "45%", bottom: "8px", fontSize: "20px", opacity: progress >= 45 ? 1 : 0.7, transition: "opacity 0.3s", zIndex: 5, transform: "translateX(-50%)" }}>🌲</span>
                                  <span style={{ position: "absolute", left: "80%", bottom: "8px", fontSize: "20px", opacity: progress >= 80 ? 1 : 0.7, transition: "opacity 0.3s", zIndex: 5, transform: "translateX(-50%)" }}>🌲</span>

                                  {currentWeather.isRain && (
                                    <>
                                      <span style={{ position: "absolute", left: "25%", top: "-10px", width: "14px", height: "14px", animation: "fall 1s linear infinite", opacity: 0.5, zIndex: 6, color: "#93c5fd" }}>
                                        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M12 21a7 7 0 0 1-7-7c0-2.05 1.25-4.46 3.53-7.23A46.2 46.2 0 0 1 12 3a46.2 46.2 0 0 1 3.47 3.77C17.75 9.54 19 11.95 19 14a7 7 0 0 1-7 7Z" /></svg>
                                      </span>
                                      <span style={{ position: "absolute", left: "55%", top: "-10px", width: "14px", height: "14px", animation: "fall 1.2s linear infinite 0.2s", opacity: 0.5, zIndex: 6, color: "#93c5fd" }}>
                                        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M12 21a7 7 0 0 1-7-7c0-2.05 1.25-4.46 3.53-7.23A46.2 46.2 0 0 1 12 3a46.2 46.2 0 0 1 3.47 3.77C17.75 9.54 19 11.95 19 14a7 7 0 0 1-7 7Z" /></svg>
                                      </span>
                                      <span style={{ position: "absolute", left: "75%", top: "-10px", width: "14px", height: "14px", animation: "fall 1.1s linear infinite 0.5s", opacity: 0.5, zIndex: 6, color: "#93c5fd" }}>
                                        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M12 21a7 7 0 0 1-7-7c0-2.05 1.25-4.46 3.53-7.23A46.2 46.2 0 0 1 12 3a46.2 46.2 0 0 1 3.47 3.77C17.75 9.54 19 11.95 19 14a7 7 0 0 1-7 7Z" /></svg>
                                      </span>
                                      <style>{`@keyframes fall { 0% { transform: translateY(0); opacity: 0.8; } 100% { transform: translateY(24px); opacity: 0; } }`}</style>
                                    </>
                                  )}

                                  <span style={{ position: "absolute", bottom: "0px", left: `calc(${progress}% - 12px)`, fontSize: "26px", filter: "drop-shadow(0 2px 2px rgba(0,0,0,0.3))", transition: "left 1s linear", zIndex: 10 }}>
                                    🚌
                                  </span>
                                </div>
                              ) : (
                                <div style={{ position: "relative", width: "100%", height: "24px", display: "flex", alignItems: "center", justifyContent: "flex-start" }}>
                                  <span style={{ fontSize: "13px", color: "rgba(255,255,255,0.8)", fontStyle: "italic", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>Schedules completed for today.</span>
                                </div>
                              )}
                            </div>

                            {/* Right Section (Weather & Time) Pinned to Right */}
                            <div className="dash__next-bar-right" style={{ display: "flex", flexDirection: "column", alignItems: "flex-end", justifyContent: "center", position: "absolute", right: "16px", top: "50%", transform: "translateY(-50%)", zIndex: 2 }}>
                              <AnimatedWeather icon={weatherBanner?.icon || "PARTLY_CLOUDY_DAY"} color="rgba(255,255,255,0.9)" size={24} animate={true} />
                              <span className="dash__next-time" style={{ fontSize: "28px", fontWeight: 800, lineHeight: "1", marginTop: "4px" }}>{nextBus.time}</span>
                              <span className="dash__next-countdown" style={{ fontSize: "12px", opacity: 0.9, marginTop: "4px", display: "flex", alignItems: "center", gap: "4px", whiteSpace: "nowrap", color: "#fff" }}>
                                <Clock size={14} color="#fff" /> {formatCountdown(nextMsLeft)}
                              </span>
                            </div>
                          </div>

                          {/* --- BACK SIDE (Fare details) --- */}
                          <div className="back" style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: "16px", background: "linear-gradient(135deg, #ef4444 0%, #7f1d1d 100%)", borderBottom: "4px solid rgba(0,0,0,0.15)", padding: "16px", borderRadius: "var(--radius-md)", width: "100%", height: "100%", backfaceVisibility: "hidden", position: "absolute", top: 0, left: 0, transform: "rotateX(180deg)", zIndex: 1, boxSizing: "border-box" }}>
                            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: "8px", flex: 1, minWidth: 0 }}>
                              <span style={{ fontSize: "16px", fontWeight: 700, textTransform: "uppercase", letterSpacing: "1px" }}>{nextBus.type === "ksrtc" ? "KSRTC" : "Private"} Bus</span>
                              <div style={{ display: "flex", gap: "12px", flexWrap: "wrap", justifyContent: "center" }}>
                                <span style={{ background: "rgba(255,255,255,0.2)", padding: "4px 10px", borderRadius: "20px", fontSize: "14px", fontWeight: 600 }}>Fare: {ticketInfo.price}</span>
                                {ticketInfo.note && <span style={{ background: "rgba(255,255,255,0.2)", padding: "4px 10px", borderRadius: "20px", fontSize: "14px", fontWeight: 600 }}>{ticketInfo.note}</span>}
                              </div>
                            </div>
                          </div>
                        </div>
                      </div>
                    );
                  })()}

                  {/* Bus card list */}
                  <div className="dash__board-wrap">
                    <div className="dash__board-head">
                      <span>Departures from <strong>{activeStop.name}</strong></span>
                      <span className="dash__board-count">{departures.filter(d => d.msLeft > -(5 * 60000)).length} buses today</span>
                    </div>
                    {activeStop.id === "pala" && (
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
                    {(destFilter && destFilter.toLowerCase().includes("ernakulam")) && (
                      <div className="dash__twincity-banner">
                        <span className="banner-icon">ℹ️</span>
                        <span><strong>Twin Cities Routing Active:</strong> Ernakulam & Vyttila are twin city transit hubs. Buses to <strong>Vyttila (near by)</strong> are included below.</span>
                      </div>
                    )}
                    {(destFilter && (destFilter.toLowerCase().includes("vyt") || destFilter.toLowerCase().includes("vyttila"))) && (
                      <div className="dash__twincity-banner">
                        <span className="banner-icon">ℹ️</span>
                        <span><strong>Twin Cities Routing Active:</strong> Vyttila & Ernakulam are twin city transit hubs. Buses to <strong>Ernakulam (near by)</strong> are included below.</span>
                      </div>
                    )}
                    {(now.getDay() === 0 || now.getDay() === 6) && (activeStop.id === "iiit_kottayam_gate" || (destFilter && destFilter.toLowerCase().includes("gate"))) && (
                      <div className="sunday-disclaimer-banner" style={{ background: "#fef2f2", border: "1px solid #fecaca", color: "#991b1b", marginBottom: "12px", padding: "10px 16px", borderRadius: "8px", display: "flex", alignItems: "center", gap: "10px" }} role="alert">
                        <span style={{ fontSize: "20px" }}>🚫</span>
                        <span><strong>Weekend Notice:</strong> Direct KSRTC buses between IIITK Gate and Pala KSRTC Depot do not operate on weekends (Saturday & Sunday).</span>
                      </div>
                    )}
                    <ul className="dash__card-list" ref={listRef}>
                      {departures.map((dep, idx) => {
                        const bKey = `${activeStop.name}_${dep.time}_${dep.operator}`.toLowerCase();
                        return (
                          <BusCard
                            key={dep._key}
                            dep={{ ...dep, busKey: bKey }}
                            stopName={activeStop.name}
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
                      {departures.length === 0 ? (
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
    </div>
  );
}
