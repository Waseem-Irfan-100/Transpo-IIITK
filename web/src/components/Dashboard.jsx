import { useEffect, useMemo, useRef, useState } from "react";
import { STOPS } from "../data/stops";
import { AutoSection, CabSection } from "./AutoCabSection";
import AuthModal from "./AuthModal";
import "./Dashboard.css";

const API_BASE = "http://127.0.0.1:8001";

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

function getTicketPriceInfo(bus, activeStopName = "") {
  const dest = (bus.destination || "").toLowerCase();
  const note = (bus.note || "").toLowerCase();
  const activeStop = activeStopName.toLowerCase();
  
  const isPala = activeStop.includes("pala");
  const goesToTarget = dest.includes("valavoor") || dest.includes("nechi") || note.includes("valavoor") || note.includes("nechi");
  
  const isTargetStop = activeStop.includes("valavoor") || activeStop.includes("nechi");
  const goesToPala = dest.includes("pala") || note.includes("pala");

  const isEligibleRoute = (isPala && goesToTarget) || (isTargetStop && goesToPala);

  // Free for Women note is universally applicable to LS buses
  const womenNote = bus.busClass === "LS" || !bus.busClass ? "Free for Women" : null;

  if (!isEligibleRoute) {
     return { price: "Check fare", note: womenNote };
  }

  // Eligible route specific pricing (Pala <-> Nechipuzhoor/Valavoor)
  if (bus.type === "private") return { price: "₹15", note: null };
  if (bus.busClass === "LS" || !bus.busClass) return { price: "₹15", note: womenNote };
  if (bus.busClass === "FP") return { price: "₹18", note: null };
  if (bus.busClass === "SF" || bus.busClass === "SP") return { price: "₹19", note: null };
  return { price: "₹15", note: null };
}

function resolveDepartures(stop, now, destFilter) {
  return stop.departures
    .filter((dep) => {
      if (!destFilter || destFilter === "ALL") return true;
      const dest = dep.destination.toLowerCase();
      const note = (dep.note || "").toLowerCase();
      const f = destFilter.toLowerCase().trim();

      // Direct destination matching
      if (dest === f) return true;
      if (f.includes("valavoor") && dest.includes("valavoor")) return true;
      if (f.includes("nechi") && dest.includes("nechi")) return true;
      if (f.includes("pala") && dest.includes("pala")) return true;
      if (f.includes("gate") && dest.includes("gate")) return true;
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
      if (f.includes("nechi") && (note.includes("via nechi") || note.includes("to nechi"))) return true;
      if (f.includes("valavoor") && (note.includes("via valavoor") || note.includes("to valavoor"))) return true;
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

      return {
        ...dep,
        _key: `${dep.time}-${dep.operator}-${idx}`,
        depAt,
        msLeft,
        isNextDay,
        ksrtcETA: ksrtcAt ? formatTime(ksrtcAt) : null,
        kottaraETA: kottaraAt ? formatTime(kottaraAt) : null,
        twinCityNotice,
        isWeekendNoService,
      };
    })
    .sort((a, b) => a.msLeft - b.msLeft);
}

function statusFor(msLeft) {
  const min = msLeft / 60000;
  if (min < 0) return { label: "Sched. Passed", tone: "passed" };
  if (min <= 15) return { label: "Due Soon", tone: "warn" };
  return { label: "Scheduled", tone: "idle" };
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

  return (
    <div className="fb-panel" role="dialog" aria-label="Suggest timing correction">
      <div className="fb-panel__header">
        <span className="fb-panel__title">
          Suggest timing correction — {dep.operator} ({dep.time})
        </span>
        <button className="fb-panel__close" onClick={onClose} aria-label="Close">✕</button>
      </div>
      {status === "success" ? (
        <div style={{ background: "#f0fdf4", border: "1px solid #bbf7d0", color: "#166534", padding: "14px", borderRadius: "8px", fontWeight: "600", textAlign: "center", margin: "8px 0" }}>
          <p style={{ margin: "0 0 6px 0", fontSize: "16px" }}>✓ Thank you!</p>
          <p style={{ margin: 0, fontSize: "13px", fontWeight: "400", color: "#15803d" }}>Your suggested timing correction has been recorded for admin verification.</p>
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
            <div style={{ background: "#fef2f2", color: "#b91c1c", border: "1px solid #fecaca", padding: "8px 12px", borderRadius: "6px", fontSize: "13px", margin: "6px 0", fontWeight: "500" }}>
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
            {status === "loading" ? "Submitting…" : "Submit Correct Time 🚀"}
          </button>
        </form>
      )}
    </div>
  );
}

// ── BusCard ──────────────────────────────────────────────────────
function BusCard({ dep, stopName, now, user, onOpenAuth, onUserRefresh, index }) {
  const [showFeedback, setShowFeedback] = useState(false);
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
        <div className="bus-card__time-block">
          <img
            src={getBusIcon(dep)}
            alt={dep.type === "ksrtc" ? "KSRTC" : "Private"}
            className="bus-card__type-img-large"
          />
          <span className="bus-card__dep-time">{dep.time}</span>
          {dep.isNextDay && <span className="bus-card__tomorrow">tmrw</span>}
        </div>

        <div className="bus-card__info">
          <div className="bus-card__top-row">
            <span className={`bus-card__type-badge bus-card__type-badge--${dep.type}`}>
              {dep.type === "ksrtc" ? "KSRTC" : "Private"}
            </span>
            {dep.busClass && (
              <span className={`bus-card__class-badge bus-card__class-badge--${dep.busClass.toLowerCase()}`}>
                {dep.busClass}
              </span>
            )}
            <span className="bus-card__operator">{dep.operator}</span>
            {cleanNote && <span className="bus-card__note">· {cleanNote}</span>}
          </div>

          <div className="bus-card__route-row">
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
            {originNote && <span className="bus-card__origin-note">{originNote}</span>}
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

          {(dep.ksrtcETA || dep.kottaraETA) && (
            <div className="bus-card__bottom-row">
              <div className="bus-card__milestones">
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
        </div>

        <div className="bus-card__right">
          {dep.isWeekendNoService ? (
            <span className="bus-card__status" style={{ background: "#fef2f2", color: "#b91c1c", border: "1px solid #fecaca", fontWeight: 700, padding: "6px 10px", borderRadius: "6px", fontSize: "12px" }}>
              🚫 No Service on Weekends
            </span>
          ) : (
            <>
              <span className={`bus-card__status bus-card__status--${status.tone}`}>
                {status.label}
              </span>
              <span className={`bus-card__countdown bus-card__countdown--${status.tone}`}>
                {formatCountdown(msLeft)}
              </span>
              {Math.abs(msLeft) <= 300000 && (
                <button
                  className="bus-card__report-btn-inline"
                  title="Suggest timing correction"
                  onClick={() => {
                    if (!showFeedback && !user) {
                      if (onOpenAuth) onOpenAuth();
                      return;
                    }
                    setShowFeedback((v) => !v);
                  }}
                >
                  {showFeedback ? "✕ Close" : "✎ Suggest timing"}
                </button>
              )}
            </>
          )}
        </div>
      </div>

      {showFeedback && (
        <FeedbackPanel
          dep={dep}
          stopName={stopName}
          onClose={() => setShowFeedback(false)}
          user={user}
          onUserRefresh={onUserRefresh}
        />
      )}
    </li>
  );
}

// ── Dashboard ────────────────────────────────────────────────────
export default function Dashboard() {
  const [now, setNow] = useState(new Date());
  const [activeSection, setActiveSection] = useState("buses");
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);
  const [showLogoutMenu, setShowLogoutMenu] = useState(false);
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
  const [activeStopId, setActiveStopId] = useState("nechipuzhoor");
  const [destFilter, setDestFilter] = useState("Pala");
  const [boardingFilter, setBoardingFilter] = useState("All");
  const [routeLabel, setRouteLabel] = useState("Nechipuzhoor to Pala");

  // Custom search inputs
  const [customOrigin, setCustomOrigin] = useState("");
  const [customDest, setCustomDest] = useState("");

  const listRef = useRef(null);

  useEffect(() => {
    const t = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  useEffect(() => {
    if (listRef.current) listRef.current.scrollTop = 0;
  }, [activeStopId, busView]);

  const activeStop = STOPS.find((s) => s.id === activeStopId) || STOPS[0];

  const departures = useMemo(
    () => {
      let deps = resolveDepartures(activeStop, now, destFilter);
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
    [activeStop.id, now, destFilter, boardingFilter]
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
    if (o.includes("nechi")) return "nechipuzhoor";
    if (o.includes("valavoor")) return "valavoor";
    if (o.includes("gate") || o.includes("iiit")) return "iiitk-gate";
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

  const originOptions = [
    "Nechipuzhoor",
    "Pala",
    "Valavoor",
    "IIITK Gate",
    "Ernakulam",
    "Vyttila",
    "Angamaly (Airport)",
  ];

  const handleSwap = () => {
    const temp = customOrigin;
    setCustomOrigin(customDest);
    setCustomDest(temp);
  };

  const availableDestinations = useMemo(() => {
    let targetStops = STOPS;
    if (customOrigin) {
      const targetStopId = mapOriginToId(customOrigin);
      const found = STOPS.find((s) => s.id === targetStopId);
      if (found) targetStops = [found];
    }

    const destSet = new Set();
    targetStops.forEach((stop) => {
      stop.departures.forEach((dep) => {
        if (dep.destination) {
          destSet.add(dep.destination);
        }
      });
    });

    // Remove the origin itself from destinations
    const origClean = customOrigin ? customOrigin.trim().toLowerCase().replace(" (airport)", "") : "";
    const results = Array.from(destSet).filter((d) => !d.toLowerCase().includes(origClean) && d !== "");

    return results.sort();
  }, [customOrigin]);

  const quickRoutes = [
    { id: "nechipuzhoor", filter: "Pala", label: "Nechipuzhoor to Pala", title: "Nechipuzhoor → Pala", sub: "Private & KSRTC", img: "/nechipuzhoor.jpg", alt: "Nechipuzhoor Stop" },
    { id: "valavoor", filter: "Pala", label: "Valavoor to Pala", title: "Valavoor → Pala", sub: "Via Kottaramattam", img: "/valavoor.jpg", alt: "Valavoor Stop" },
    { id: "pala", filter: "Valavoor", label: "Pala to Valavoor", title: "Pala → Valavoor", sub: "Campus Return Buses", img: "/pala.png", alt: "Pala Town" },
    { id: "pala", filter: "Nechipuzhoor", label: "Pala to Nechipuzhoor", title: "Pala → Nechipuzhoor", sub: "Hostel Junction", img: "/pala.png", alt: "Pala Town" },
    { id: "pala", filter: "IIITK Gate", label: "Pala to IIITK Gate", title: "Pala → IIITK Gate", sub: "Direct KSRTC Service", img: "/pala.png", alt: "Pala KSRTC Depot", highlight: true },
    { id: "iiitk-gate", filter: "Pala", label: "IIITK Gate to Pala", title: "IIITK Gate → Pala", sub: "Direct KSRTC Service", img: "/gate.jpg", alt: "IIITK Campus Gate", highlight: true },
  ].filter((qr) => {
    const s = STOPS.find((st) => st.id === qr.id);
    return s && resolveDepartures(s, now, qr.filter).length > 0;
  });

  useEffect(() => {
    if (customDest !== "" && availableDestinations.length > 0 && !availableDestinations.includes(customDest)) {
      setCustomDest("");
    }
  }, [availableDestinations, customDest]);


  return (
    <div className="dash">
      {/* ── Header ── */}
      <header className="dash__header">
        <div className="dash__brand">
          <img src="/transpo-logo.png" alt="Transpo" className="dash__logo" />
          <div className="dash__brand-text">
            <span className="dash__brand-name">TRANSPO</span>
            <span className="dash__brand-sub">IIIT Kottayam · Smart Campus Mobility</span>
          </div>
        </div>
        <div className="dash__header-right">
          <div className="dash__header-logos">
            <img src="/trendles_logo.png" alt="Trendles" className="dash__partner-img--trendles" title="Trendles" />
            <img src="/iiitk_logo.png" alt="IIIT Kottayam" className="dash__partner-img--iiitk" title="IIIT Kottayam" />
          </div>
          <div className="dash__time-auth-stack">
            <div className="dash__clock-wrap">
              <span className="dash__clock-dot" />
              <span className="dash__clock">{formatClock(now)}</span>
            </div>
            {user ? (
              <div className="dash__user-badge" style={{ position: "relative", display: "flex", alignItems: "center", gap: "6px", background: "#f8fafc", border: "1px solid #cbd5e1", padding: "4px 10px", borderRadius: "16px" }}>
                <span className="dash__user-info" style={{ fontWeight: 700, color: "#1e293b", fontSize: "12px", margin: 0, textTransform: "capitalize" }}>
                  {formatUserName(user)}
                </span>
                <button
                  className="dash__dots-btn"
                  onClick={() => setShowLogoutMenu(!showLogoutMenu)}
                  title="Account Menu"
                  style={{ background: "transparent", border: "none", cursor: "pointer", fontSize: "18px", lineHeight: 1, color: "#475569", padding: "0 2px" }}
                >
                  ⋮
                </button>
                {showLogoutMenu && (
                  <div style={{
                    position: "absolute",
                    right: 0,
                    top: "100%",
                    marginTop: "6px",
                    background: "#ffffff",
                    border: "1px solid #e2e8f0",
                    borderRadius: "8px",
                    boxShadow: "0 10px 25px rgba(15, 23, 42, 0.15)",
                    padding: "6px",
                    zIndex: 999,
                    minWidth: "110px"
                  }}>
                    <button
                      onClick={() => {
                        localStorage.removeItem("transpo_user");
                        setUser(null);
                        setShowLogoutMenu(false);
                      }}
                      style={{
                        width: "100%",
                        padding: "8px 12px",
                        textAlign: "left",
                        background: "transparent",
                        border: "none",
                        color: "#ef4444",
                        fontWeight: 600,
                        cursor: "pointer",
                        borderRadius: "6px",
                        fontSize: "13px",
                        display: "flex",
                        alignItems: "center",
                        gap: "6px"
                      }}
                      onMouseOver={(e) => e.currentTarget.style.background = "#fef2f2"}
                      onMouseOut={(e) => e.currentTarget.style.background = "transparent"}
                    >
                      🚪 Log out
                    </button>
                  </div>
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

      {/* ── Top-level Service Sections Navigation ── */}
      <nav className="dash__section-nav" aria-label="Main service section">
        <button
          className={`section-tab ${activeSection === "buses" ? "is-active" : ""}`}
          onClick={() => setActiveSection("buses")}
        >
          <span className="tab-icon">🚌</span> Bus Timings
        </button>
        <button
          className={`section-tab ${activeSection === "autos" ? "is-active" : ""}`}
          onClick={() => setActiveSection("autos")}
        >
          <span className="tab-icon">🛺</span> Auto Contacts
        </button>
        <button
          className={`section-tab ${activeSection === "cabs" ? "is-active" : ""}`}
          onClick={() => setActiveSection("cabs")}
        >
          <span className="tab-icon">🚖</span> Cab Drivers
        </button>
      </nav>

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
                <div>
                  <h3 className="bus-hero-card__title">Bus Schedules</h3>
                  <p className="bus-hero-card__sub">Select a frequent campus connection or search any route.</p>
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
                          <img src={qr.img} className="quick-route-img" alt={qr.alt} />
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
                    <span>Search a specific route</span>
                  </div>
                  <div className="search-inputs-row">
                    <div className="input-group">
                      <label>From (Departure)</label>
                      <select
                        value={customOrigin}
                        onChange={(e) => setCustomOrigin(e.target.value)}
                        required
                      >
                        <option value="" disabled style={{ display: "none" }}>
                          Select departure stop...
                        </option>
                        {originOptions.map((t) => (
                          <option key={t} value={t}>
                            {t}
                          </option>
                        ))}
                      </select>
                    </div>

                    <button type="button" className="swap-btn" onClick={handleSwap} title="Swap stops" aria-label="Swap departure and destination">
                      ⇆
                    </button>

                    <div className="input-group">
                      <label>To (Destination)</label>
                      <select
                        value={customDest}
                        onChange={(e) => setCustomDest(e.target.value)}
                        required
                        disabled={availableDestinations.length === 0}
                      >
                        <option value="" disabled style={{ display: "none" }}>
                          Select destination stop...
                        </option>
                        {availableDestinations.map((t) => (
                          <option key={t} value={t}>
                            {t}
                          </option>
                        ))}
                      </select>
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
              <div className="list-page-top">
                <button className="back-to-search-btn" onClick={() => setBusView("base")}>
                  &larr; Route Search
                </button>
                <div className="current-route-badge">
                  <span>Showing route: <strong>{routeLabel}</strong></span>
                </div>
              </div>

              {/* Next bus summary bar */}
              {nextBus && (() => {
                const ticketInfo = getTicketPriceInfo(nextBus, activeStop.name);
                // Activate slider only 30 mins before the bus, otherwise it stays parked (0)
                const progress = Math.max(0, Math.min(100, 100 - (nextMsLeft / (30 * 60000)) * 100));
                return (
                  <div className="dash__next-bar" style={{ position: "relative", minHeight: "80px", overflow: "hidden", display: "flex", alignItems: "center", justifyContent: "space-between", gap: "16px", borderBottom: "4px solid rgba(0,0,0,0.15)", padding: "16px" }}>
                    
                    {/* Left Section (Text + Slider) */}
                    <div style={{ display: "flex", flexDirection: "column", gap: "16px", flex: 1, minWidth: 0 }}>
                      
                      {/* Top: 1-line Text */}
                      <div style={{ display: "flex", alignItems: "center", gap: "8px", flexWrap: "nowrap", overflowX: "auto", scrollbarWidth: "none", msOverflowStyle: "none" }}>
                        <style>{`div::-webkit-scrollbar { display: none; }`}</style>
                        <span className="dash__next-label" style={{ whiteSpace: "nowrap", opacity: 0.9 }}>Next bus</span>
                        
                        {!(nextBus.type === "ksrtc" && nextBus.operator.toUpperCase() === "KSRTC") && (
                          <span className="dash__next-op" style={{ fontSize: "16px", fontWeight: 700, whiteSpace: "nowrap", flexShrink: 0 }}>{nextBus.operator}</span>
                        )}
                        
                        <span className={`bus-card__type-badge bus-card__type-badge--${nextBus.type} dash__next-badge`} style={{ whiteSpace: "nowrap", flexShrink: 0 }}>
                          {nextBus.type === "ksrtc" ? "KSRTC" : "Private"}
                        </span>
                        
                        <span className="dash__next-price" style={{ fontSize: "13px", fontWeight: 700, background: "rgba(255,255,255,0.2)", padding: "4px 10px", borderRadius: "6px", border: "1px solid rgba(255,255,255,0.3)", marginLeft: "4px", whiteSpace: "nowrap", flexShrink: 0 }}>
                          {ticketInfo.price}
                        </span>
                        
                        {ticketInfo.note && (
                          <span className="dash__next-price-note" style={{ fontSize: "12px", fontWeight: 600, background: "rgba(255,255,255,0.2)", padding: "4px 10px", borderRadius: "6px", border: "1px solid rgba(255,255,255,0.3)", whiteSpace: "nowrap", flexShrink: 0 }}>
                            {ticketInfo.note}
                          </span>
                        )}
                      </div>

                      {/* Bottom: Moving Slider */}
                      {(!nextBus.isNextDay || nextMsLeft <= 30 * 60000) ? (
                        <div className="dash__next-slider" style={{ position: "relative", width: "100%", height: "24px", marginTop: "4px" }}>
                          {/* Background track (grey/disabled) */}
                          <div style={{ position: "absolute", bottom: "4px", left: 0, right: 0, height: "0px", borderBottom: "3px dashed rgba(255,255,255,0.3)" }} />
                          {/* Filled track (white/passed) */}
                          <div style={{ position: "absolute", bottom: "4px", left: 0, width: `${progress}%`, height: "0px", borderBottom: "3px dashed #ffffff", transition: "width 1s linear" }} />

                          <span style={{ position: "absolute", left: "15%", bottom: "8px", fontSize: "16px", opacity: progress >= 15 ? 1 : 0.7, transition: "opacity 0.3s", zIndex: 5 }}>🌲</span>
                          <span style={{ position: "absolute", left: "45%", bottom: "8px", fontSize: "16px", opacity: progress >= 45 ? 1 : 0.7, transition: "opacity 0.3s", zIndex: 5 }}>🌲</span>
                          <span style={{ position: "absolute", left: "80%", bottom: "8px", fontSize: "16px", opacity: progress >= 80 ? 1 : 0.7, transition: "opacity 0.3s", zIndex: 5 }}>🌲</span>
                          
                          <span style={{ position: "absolute", bottom: "0px", left: `calc(${progress}% - 12px)`, fontSize: "20px", filter: "drop-shadow(0 2px 2px rgba(0,0,0,0.3))", transition: "left 1s linear", zIndex: 10 }}>
                            🚌
                          </span>
                        </div>
                      ) : (
                        <div className="dash__next-slider" style={{ position: "relative", width: "100%", height: "24px", marginTop: "4px" }}>
                           <span style={{ fontSize: "13px", color: "rgba(255,255,255,0.8)", fontStyle: "italic" }}>Schedules completed for today.</span>
                        </div>
                      )}
                    </div>

                    {/* Right Section (Time) */}
                    <div className="dash__next-bar-right" style={{ display: "flex", flexDirection: "column", alignItems: "flex-end", zIndex: 2, whiteSpace: "nowrap", flexShrink: 0 }}>
                      <span className="dash__next-time" style={{ fontSize: "28px", fontWeight: 800, lineHeight: "1" }}>{nextBus.time}</span>
                      <span className="dash__next-countdown" style={{ fontSize: "12px", opacity: 0.9, marginTop: "4px" }}>
                        ⏳ {formatCountdown(nextMsLeft)}
                      </span>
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
                {(now.getDay() === 0 || now.getDay() === 6) && (activeStop.id === "iiitk-gate" || (destFilter && destFilter.toLowerCase().includes("gate"))) && (
                  <div className="sunday-disclaimer-banner" style={{ background: "#fef2f2", border: "1px solid #fecaca", color: "#991b1b", marginBottom: "12px", padding: "10px 16px", borderRadius: "8px", display: "flex", alignItems: "center", gap: "10px" }} role="alert">
                    <span style={{ fontSize: "20px" }}>🚫</span>
                    <span><strong>Weekend Notice:</strong> Direct KSRTC buses between IIITK Gate and Pala KSRTC Depot do not operate on weekends (Saturday & Sunday).</span>
                  </div>
                )}
                <ul className="dash__card-list" ref={listRef}>
                  {departures.map((dep, idx) => (
                    <BusCard
                      key={dep._key}
                      dep={dep}
                      stopName={activeStop.name}
                      now={now}
                      user={user}
                      onOpenAuth={() => setIsAuthModalOpen(true)}
                      onUserRefresh={refreshUser}
                      index={idx}
                    />
                  ))}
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

      {/* ── Auth Modal ── */}
      {isAuthModalOpen && (
        <AuthModal
          isOpen={isAuthModalOpen}
          onClose={() => setIsAuthModalOpen(false)}
          onAuthSuccess={(u) => {
            setUser(u);
            refreshUser();
          }}
        />
      )}

      {/* ── Footer ── */}
      <footer className="dash__footer">
        <div className="dash__footer-content">
          <div className="dash__footer-logos">
            <img src="/trendles_logo.png" alt="Trendles" className="footer-logo--trendles" />
            <span className="footer-logo-sep">✕</span>
            <img src="/iiitk_logo.png" alt="IIIT Kottayam" className="footer-logo--iiitk" />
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
        <p style={{ margin: 0 }}>Powered By - <strong>Team Trendles</strong></p>
      </div>
    </div>
  );
}
