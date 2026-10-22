import { useState, useEffect, useRef } from "react";
import { useBackClose } from "../navHistory";
import { DotLottieReact } from '@lottiefiles/dotlottie-react';
import "./CommunitySection.css";

const API_BASE = import.meta.env.VITE_API_BASE || "/api";

async function fetchCoordinates(address) {
  if (!address) return null;
  try {
    const res = await fetch(`https://photon.komoot.io/api/?q=${encodeURIComponent(address + ', Kerala')}&limit=1`);
    const data = await res.json();
    if (data && data.features && data.features.length > 0) {
      const coords = data.features[0].geometry.coordinates;
      return { lat: coords[1], lon: coords[0] };
    }
  } catch (e) { }
  return null;
}

async function fetchDistance(origin, dest) {
  const coords1 = await fetchCoordinates(origin);
  const coords2 = await fetchCoordinates(dest);
  if (!coords1 || !coords2) return 0;
  try {
    const res = await fetch(`https://router.project-osrm.org/route/v1/driving/${coords1.lon},${coords1.lat};${coords2.lon},${coords2.lat}?overview=false`);
    const data = await res.json();
    if (data.routes && data.routes.length > 0) {
      return parseFloat((data.routes[0].distance / 1000).toFixed(1)); // km
    }
  } catch (e) { }
  return 0;
}

function TypewriterText({ text, speed = 15 }) {
  const [displayedText, setDisplayedText] = useState("");

  useEffect(() => {
    let index = 0;
    const interval = setInterval(() => {
      setDisplayedText(text.slice(0, index + 1));
      index++;
      if (index >= text.length) clearInterval(interval);
    }, speed);
    return () => clearInterval(interval);
  }, [text, speed]);

  return <span>{displayedText}</span>;
}

function LocationInput({ label, value, onChange, placeholder, required = false }) {
  const [suggestions, setSuggestions] = useState([]);
  const [showDropdown, setShowDropdown] = useState(false);

  useEffect(() => {
    if (value.length < 3) {
      setSuggestions([]);
      return;
    }
    const delay = setTimeout(async () => {
      try {
        const res = await fetch(`https://photon.komoot.io/api/?q=${encodeURIComponent(value + ', Kerala')}&limit=5`);
        const data = await res.json();
        if (data && data.features) {
          setSuggestions(data.features.map(f => {
            const p = f.properties;
            return [p.name, p.city, p.state].filter(Boolean).join(', ');
          }).filter((v, i, a) => a.indexOf(v) === i));
        } else {
          setSuggestions([]);
        }
      } catch (e) { }
    }, 600);
    return () => clearTimeout(delay);
  }, [value]);

  return (
    <div className="community__form-group" style={{ position: "relative", flex: "1 1 150px", zIndex: showDropdown ? 100 : 1 }}>
      <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--text-secondary)", marginBottom: "6px", textTransform: "uppercase", letterSpacing: "0.5px" }}>{label}</label>
      <input
        type="text"
        value={value}
        onChange={e => { onChange(e.target.value); setShowDropdown(true); }}
        onFocus={() => setShowDropdown(true)}
        onBlur={() => setTimeout(() => setShowDropdown(false), 200)}
        required={required}
        placeholder={placeholder}
        autoComplete="off"
        className="community__input"
      />
      {showDropdown && suggestions.length > 0 && (
        <ul className="community__location-dropdown">
          {suggestions.map((s, i) => (
            <li key={i} className="community__location-option" onClick={() => { onChange(s); setShowDropdown(false); }}>
              {s}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export function CommunitySection({ user, onOpenAuth }) {
  const [pools, setPools] = useState([]);
  const previousPoolsRef = useRef([]);
  const [toastMsg, setToastMsg] = useState(null);
  const [loading, setLoading] = useState(true);
  const [globalScore, setGlobalScore] = useState(0);

  const [poolForm, setPoolForm] = useState({
    origin: "IIIT Kottayam", destination: "", vehicle_type: "Auto", people_required: 3, departure_date: new Date().toISOString().split('T')[0], departure_time: "",
    total_price: 0, driver_phone: ""
  });
  const [poolSubmitStatus, setPoolSubmitStatus] = useState("idle");
  const [poolSubmitError, setPoolSubmitError] = useState("");
  const [showPoolForm, setShowPoolForm] = useState(false);
  const [showExplainer, setShowExplainer] = useState(false);

  const [expandedPools, setExpandedPools] = useState({});
  const [destFilter, setDestFilter] = useState("All");
  const [showPrivacyConfirm, setShowPrivacyConfirm] = useState(false);
  const [pendingAction, setPendingAction] = useState(null);
  const [modalPhone, setModalPhone] = useState(user?.phone_number || "");
  useBackClose(showPoolForm, () => setShowPoolForm(false));
  useBackClose(showPrivacyConfirm, () => setShowPrivacyConfirm(false));

  const userEmail = (user?.college_mail_id || user?.email || "").toLowerCase();

  const togglePoolInfo = (id) => setExpandedPools(prev => ({ ...prev, [id]: !prev[id] }));

  const processPendingAction = async () => {
    if (modalPhone && user && userEmail) {
      try {
        await fetch(`${API_BASE}/users/${encodeURIComponent(userEmail)}/phone`, {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
            ...(user.token ? { "Authorization": `Bearer ${user.token}` } : {})
          },
          body: JSON.stringify({ phone: modalPhone })
        });
      } catch (e) { }
    }
    localStorage.setItem("transpo_pool_privacy_accepted", "true");
    if (pendingAction?.type === 'create') {
      executeCreatePool();
    } else if (pendingAction?.type === 'join') {
      executeToggleInterest(pendingAction.poolId);
    }
    setShowPrivacyConfirm(false);
  };

  const executeCreatePool = async () => {
    setPoolSubmitStatus("loading");
    setPoolSubmitError("");
    setShowPrivacyConfirm(false);
    try {
      const distance_km = await fetchDistance(poolForm.origin, poolForm.destination);
      const payload = { ...poolForm, distance_km };

      const res = await fetch(`${API_BASE}/pools/?email=${encodeURIComponent(userEmail)}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (res.ok) {
        setPoolSubmitStatus("success");
        setPoolForm({ origin: "IIIT Kottayam", destination: "", vehicle_type: "Auto", people_required: 3, departure_date: new Date().toISOString().split('T')[0], departure_time: "", total_price: 0, driver_phone: "" });
        fetchPools();
        setTimeout(() => { setPoolSubmitStatus("idle"); setShowPoolForm(false); }, 3000);
      } else {
        const err = await res.json();
        throw new Error(err.detail?.message || err.detail || "Failed to create pool");
      }
    } catch (err) {
      setPoolSubmitStatus("error");
      setPoolSubmitError(err.message);
    }
  };

  const handlePoolSubmit = async (e) => {
    e.preventDefault();
    if (!user) {
      onOpenAuth();
      return;
    }
    const hasAccepted = localStorage.getItem("transpo_pool_privacy_accepted");
    if (!hasAccepted) {
      setPendingAction({ type: 'create' });
      setModalPhone(user?.phone_number || "");
      setShowPrivacyConfirm(true);
    } else {
      executeCreatePool();
    }
  };

  const handleStartJourney = async (poolId) => {
    if (!window.confirm("Confirm pool and start journey? This will award CO2 points and archive the request.")) return;
    try {
      const res = await fetch(`${API_BASE}/pools/${poolId}/start?email=${encodeURIComponent(userEmail)}`, { method: "POST" });
      if (res.ok) {
        fetchPools();
        fetchStats();
      } else {
        alert("Failed to start journey.");
      }
    } catch (e) {
      alert("Error starting journey.");
    }
  };

  const handleClosePool = async (id) => {
    if (!window.confirm("Are you sure you want to cancel this pool? No points will be awarded.")) return;
    try {
      await fetch(`${API_BASE}/pools/${id}?email=${encodeURIComponent(userEmail)}`, { method: "DELETE" });
      fetchPools();
    } catch {
      // ignore
    }
  };

  const fetchStats = async () => {
    try {
      const res = await fetch(`${API_BASE}/stats/community-score`);
      if (res.ok) {
        const data = await res.json();
        setGlobalScore(data.total_score);
      }
    } catch (e) { }
  };

  const fetchPools = async () => {
    try {
      const res = await fetch(`${API_BASE}/pools/`);
      if (res.ok) {
        const data = await res.json();

        // Notifications Diffing
        if (previousPoolsRef.current.length > 0) {
          const prev = previousPoolsRef.current;

          // Check for new pools globally
          const newPools = data.filter(p => !prev.find(op => op.id === p.id));
          const otherNewPools = newPools.filter(p => !user || p.creator.toLowerCase() !== userEmail);

          if (otherNewPools.length > 0) {
            const p = otherNewPools[0];
            setToastMsg(`🔔 New Pool: Someone is going from ${p.origin} to ${p.destination}!`);
            setTimeout(() => setToastMsg(null), 6000);
          }

          // Check if someone joined my pool
          if (user) {
            const myPrevPools = prev.filter(p => p.creator.toLowerCase() === userEmail);
            const myNewPools = data.filter(p => p.creator.toLowerCase() === userEmail);

            myNewPools.forEach(np => {
              const op = myPrevPools.find(p => p.id === np.id);
              if (op) {
                const newJoins = np.interests.filter(ni => !op.interests.find(oi => oi.id === ni.id));
                if (newJoins.length > 0) {
                  setToastMsg(`🎉 Great news! ${newJoins[0].user_name || 'Someone'} requested to join your pool to ${np.destination}!`);
                  setTimeout(() => setToastMsg(null), 8000);
                }
              }
            });
          }
        }
        previousPoolsRef.current = data;
        setPools(data);
      }
    } catch (e) {
      console.error("Failed to fetch pools", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPools();
    fetchStats();
    const interval = setInterval(() => { fetchPools(); fetchStats(); }, 15000); // refresh every 15s
    return () => clearInterval(interval);
  }, []);

  const executeToggleInterest = async (poolId) => {
    setPools(prev => prev.map(p => {
      if (p.id !== poolId) return p;
      const hasInterest = p.interests.some(i => (i.user_email || i.user_roll) === userEmail);

      const newInterests = hasInterest
        ? p.interests.filter(i => (i.user_email || i.user_roll) !== userEmail)
        : [...p.interests, { id: Date.now(), user_email: userEmail, status: "pending", joined_at: new Date().toISOString() }];

      return { ...p, interests: newInterests };
    }));

    try {
      await fetch(`${API_BASE}/pools/${poolId}/interest?email=${encodeURIComponent(userEmail)}`, {
        method: "POST"
      });
      fetchPools();
    } catch (e) {
      // ignore
    }
  };

  const handleToggleInterest = async (poolId) => {
    if (!user) {
      onOpenAuth();
      return;
    }
    const hasAccepted = localStorage.getItem("transpo_pool_privacy_accepted");
    const pool = pools.find(p => p.id === poolId);
    const hasInterest = pool && pool.interests.some(i => (i.user_email || i.user_roll) === userEmail);

    if (!hasAccepted && !hasInterest) {
      setPendingAction({ type: 'join', poolId });
      setModalPhone(user?.phone_number || "");
      setShowPrivacyConfirm(true);
    } else {
      executeToggleInterest(poolId);
    }
  };

  const handleUpdateStatus = async (poolId, targetUserEmail, status) => {
    try {
      // Optimistic update
      setPools(prev => prev.map(p => {
        if (p.id !== poolId) return p;
        return {
          ...p,
          interests: p.interests.map(i => (i.user_email || i.user_roll) === targetUserEmail ? { ...i, status } : i)
        };
      }));

      await fetch(`${API_BASE}/pools/${poolId}/interest/${encodeURIComponent(targetUserEmail)}?email=${encodeURIComponent(userEmail)}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status })
      });
    } catch (e) {
      fetchPools(); // Revert on failure
    }
  };

  return (
    <div className="community-wrap" style={{ position: "relative" }}>
      {toastMsg && (
        <div style={{ position: "fixed", top: "20px", left: "50%", transform: "translateX(-50%)", background: "var(--surface-0)", color: "var(--text-primary)", padding: "16px 24px", borderRadius: "12px", boxShadow: "0 10px 40px rgba(0,0,0,0.15)", border: "1px solid var(--border-strong)", zIndex: 9999, fontWeight: 600, fontSize: "14px", display: "flex", alignItems: "center", gap: "12px", animation: "slideDown 0.3s ease-out forwards" }}>
          {toastMsg}
          <button onClick={() => setToastMsg(null)} style={{ background: "transparent", border: "none", color: "var(--text-secondary)", cursor: "pointer", fontSize: "16px", padding: "4px" }}>✕</button>
        </div>
      )}


      <div
        className="community__explainer"
        style={{ background: "var(--brand-muted, rgba(74, 124, 71, 0.1))", padding: "16px 20px", borderRadius: "12px", marginBottom: "20px", border: "1px solid var(--brand)", display: "flex", flexDirection: "column", gap: "8px", cursor: "pointer", transition: "all 0.3s ease" }}
        onClick={() => setShowExplainer(!showExplainer)}
      >
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="var(--brand)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
              <circle cx="9" cy="7" r="4"></circle>
              <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
              <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
            </svg>
            <h3 style={{ margin: 0, color: "var(--brand)", fontSize: "16px", fontWeight: "700" }}>
              <TypewriterText text="How Community Pools Work" speed={50} />
            </h3>
          </div>
          <button style={{ background: "transparent", border: "none", padding: "4px", display: "flex", alignItems: "center", justifyContent: "center", cursor: "pointer", color: "var(--brand)", transform: showExplainer ? "rotate(180deg)" : "rotate(0deg)", transition: "transform 0.3s ease" }}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <circle cx="12" cy="12" r="10"></circle>
              <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path>
              <line x1="12" y1="17" x2="12.01" y2="17"></line>
            </svg>
          </button>
        </div>
        {showExplainer && (
          <p style={{ margin: 0, fontSize: "14px", color: "var(--text-secondary)", lineHeight: "1.5", marginTop: "8px" }}>Going somewhere?
            <ul>
              <li>Create a pool request! </li>
              <li>Allow others to join your pool to share an auto or cab. </li>
              <li>Once you accept them, their phone numbers will be shared with you to coordinate the ride.</li>
              <li>Splitting rides saves money and reduces CO₂ emissions! </li>
            </ul>
          </p>
        )}
      </div>

      {showPrivacyConfirm && (
        <div className="privacy-modal-overlay" style={{ position: "fixed", top: 0, left: 0, right: 0, bottom: 0, background: "rgba(0,0,0,0.5)", zIndex: 10000, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <div className="privacy-modal-content" style={{ background: "var(--surface-0)", padding: "24px", borderRadius: "16px", width: "90%", maxWidth: "400px" }}>
            <h3 style={{ margin: "0 0 12px 0", color: "var(--text-primary)" }}>Community Pooling Setup</h3>
            <p style={{ margin: "0 0 16px 0", fontSize: "14px", color: "var(--text-secondary)", lineHeight: 1.5 }}>
              To ensure safety and coordination, your mobile number will be visible to members of your pool. Please verify your contact number below.
            </p>
            <div style={{ marginBottom: "20px" }}>
              <label style={{ display: "block", marginBottom: "8px", fontSize: "13px", fontWeight: "600", color: "var(--text-primary)" }}>Mobile Number <span style={{ color: "var(--brand)" }}>*</span></label>
              <input
                type="tel"
                value={modalPhone}
                onChange={e => setModalPhone(e.target.value)}
                placeholder="e.g. 9876543210"
                style={{ width: "100%", padding: "12px", borderRadius: "8px", border: "1px solid var(--border)", background: "var(--surface-1)", color: "var(--text-primary)", outline: "none" }}
              />
            </div>
            <div style={{ display: "flex", gap: "12px", width: "100%" }}>
              <button onClick={() => setShowPrivacyConfirm(false)} style={{ flex: 1, padding: "12px", borderRadius: "8px", border: "1px solid var(--border)", background: "transparent", color: "var(--text-primary)", fontWeight: "600", cursor: "pointer" }}>Cancel</button>
              <button
                onClick={processPendingAction}
                disabled={modalPhone.length < 10}
                style={{ flex: 1, padding: "12px", borderRadius: "8px", border: "none", background: "var(--brand)", color: "#fff", fontWeight: "600", cursor: "pointer", opacity: modalPhone.length < 10 ? 0.5 : 1 }}
              >
                I Accept
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="create-pool-banner">
        <div style={{ flex: 1 }}>
          <h3>Heading somewhere? Start a pool!</h3>
          <p style={{ margin: '8px 0 16px 0', opacity: 0.9 }}>Create a request and let others join you.</p>
          <button
            className="create-pool-btn"
            onClick={() => {
              if (!user) onOpenAuth();
              else setShowPoolForm(!showPoolForm);
            }}
          >
            {showPoolForm ? "Cancel Request" : "Create a Pool Request"}
          </button>
        </div>
        <div style={{ width: '120px', height: '120px', flexShrink: 0, marginTop: '-20px', marginBottom: '-20px', marginRight: '-10px' }}>
          <DotLottieReact
            src="https://lottie.host/cf600595-2922-4b14-8d2d-bf94fced80bc/Bzx7xeXqaS.lottie"
            loop
            autoplay
          />
        </div>
      </div>

      {showPoolForm && (
        <form className="community__report-form" onSubmit={handlePoolSubmit} style={{ marginBottom: "32px", background: "var(--surface-0)", padding: "24px", borderRadius: "16px", border: "1px solid var(--border-light)", boxShadow: "0 8px 30px rgba(0,0,0,0.06)" }}>
          <h4 style={{ margin: "0 0 20px 0", fontSize: "18px", color: "var(--text-primary)" }}>Start a New Pool</h4>
          <div style={{ display: "flex", gap: "16px", flexWrap: "wrap", marginBottom: "16px" }}>
            <LocationInput
              label="From (Origin)"
              value={poolForm.origin}
              onChange={val => setPoolForm(f => ({ ...f, origin: val }))}
              required
              placeholder="e.g. IIIT Kottayam"
            />
            <LocationInput
              label="To (Destination)"
              value={poolForm.destination}
              onChange={val => setPoolForm(f => ({ ...f, destination: val }))}
              required
              placeholder="e.g. Pala"
            />
          </div>
          <div style={{ display: "flex", gap: "16px", flexWrap: "wrap", marginBottom: "20px" }}>
            <div className="community__form-group" style={{ flex: "1 1 120px" }}>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--text-secondary)", marginBottom: "6px", textTransform: "uppercase", letterSpacing: "0.5px" }}>Vehicle Type</label>
              <select className="community__input" value={poolForm.vehicle_type} onChange={e => {
                const vt = e.target.value;
                const maxCap = vt === "Auto" ? 4 : 8;
                setPoolForm(f => ({
                  ...f,
                  vehicle_type: vt,
                  people_required: Math.min(f.people_required, maxCap)
                }));
              }}>
                <option value="Auto">Auto</option>
                <option value="Cab">Cab</option>
              </select>
            </div>
            <div className="community__form-group" style={{ flex: "1 1 120px" }}>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--text-secondary)", marginBottom: "6px", textTransform: "uppercase", letterSpacing: "0.5px" }}>Journey Date</label>
              <input type="date" className="community__input" value={poolForm.departure_date} onChange={e => setPoolForm(f => ({ ...f, departure_date: e.target.value }))} required min={new Date().toISOString().split('T')[0]} />
            </div>
            <div className="community__form-group" style={{ flex: "1 1 120px" }}>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--text-secondary)", marginBottom: "6px", textTransform: "uppercase", letterSpacing: "0.5px" }}>Time</label>
              <input type="time" className="community__input" value={poolForm.departure_time} onChange={e => setPoolForm(f => ({ ...f, departure_time: e.target.value }))} required />
            </div>
            <div className="community__form-group" style={{ flex: "1 1 100px" }}>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--text-secondary)", marginBottom: "6px", textTransform: "uppercase", letterSpacing: "0.5px" }}>Required</label>
              <input type="number" className="community__input" min="1" max={poolForm.vehicle_type === "Auto" ? 4 : 8} value={poolForm.people_required} onChange={e => setPoolForm(f => ({ ...f, people_required: parseInt(e.target.value) }))} required />
            </div>
            <div className="community__form-group" style={{ flex: "1 1 100px" }}>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--text-secondary)", marginBottom: "6px", textTransform: "uppercase", letterSpacing: "0.5px" }}>Total Est. Fare (₹)</label>
              <input type="number" className="community__input" min="0" value={poolForm.total_price} onChange={e => setPoolForm(f => ({ ...f, total_price: parseFloat(e.target.value) || 0 }))} required />
            </div>
            <div className="community__form-group" style={{ flex: "1 1 100%", marginTop: "12px" }}>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--text-secondary)", marginBottom: "6px", textTransform: "uppercase", letterSpacing: "0.5px" }}>Driver Phone (Optional)</label>
              <input type="tel" className="community__input" placeholder="e.g. 9876543210" value={poolForm.driver_phone} onChange={e => setPoolForm(f => ({ ...f, driver_phone: e.target.value }))} />
            </div>
          </div>
          {poolSubmitError && <p style={{ color: "var(--error-light)", margin: "0 0 16px 0", fontSize: "14px", padding: "12px", background: "var(--error-bg)", borderRadius: "8px" }}>{poolSubmitError}</p>}
          <button type="submit" className="create-pool-btn" style={{ width: "100%", padding: "14px", fontSize: "15px", borderRadius: "10px" }} disabled={poolSubmitStatus === "loading"}>
            {poolSubmitStatus === "loading" ? "Calculating Distance & Creating..." : "Start Pool Request"}
          </button>
          {poolSubmitStatus === "success" && <p style={{ color: "var(--signal-success-text)", marginTop: "12px", fontSize: "14px", textAlign: "center", fontWeight: "600" }}>Pool created successfully! 🌱</p>}
        </form>
      )}

      <div className="pool-filters" style={{ display: 'flex', gap: '8px', overflowX: 'auto', paddingBottom: '12px', marginBottom: '16px', scrollbarWidth: 'none' }}>
        {["All", ...new Set(pools.map(p => p.destination))].map(dest => (
          <button
            key={dest}
            onClick={() => setDestFilter(dest)}
            style={{
              padding: '6px 16px',
              borderRadius: '20px',
              border: destFilter === dest ? 'none' : '1px solid var(--border)',
              background: destFilter === dest ? 'var(--brand)' : 'var(--surface-0)',
              color: destFilter === dest ? '#fff' : 'var(--text-primary)',
              fontWeight: 600,
              fontSize: '13px',
              whiteSpace: 'nowrap',
              cursor: 'pointer',
              transition: 'all 0.2s',
              flexShrink: 0
            }}
          >
            {dest}
          </button>
        ))}
      </div>

      {loading && pools.length === 0 ? (
        <div style={{ textAlign: "center", padding: "40px" }}>Loading active pools...</div>
      ) : pools.length === 0 ? (
        <div className="pool-empty">
          <h4>No Active Pools</h4>
          <p>There are no open pool requests right now. Be the first to create one!</p>
        </div>
      ) : (
        <ul className="pool-list">
          {pools.filter(p => destFilter === "All" || p.destination === destFilter).map(pool => {
            const currentEmail = (user?.college_mail_id || user?.email || user?.roll_number || "").toLowerCase();
            const isCreator = Boolean(currentEmail && pool.creator && currentEmail === pool.creator.toLowerCase());
            const myInterest = currentEmail ? pool.interests.find(i => {
              const iEmail = (i.user_email || i.user_roll || "").toLowerCase();
              return iEmail && iEmail === currentEmail;
            }) : null;
            const hasJoined = !!myInterest;

            // Safe Date Parser
            let safeDate = "Invalid Date";
            if (pool.departure_date) {
              const d = new Date(pool.departure_date);
              if (!isNaN(d.getTime())) {
                safeDate = d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short' });
              } else {
                const parts = pool.departure_date.split(/[-/]/);
                if (parts.length === 3) {
                  const pd = new Date(`${parts[2]}-${parts[1]}-${parts[0]}`);
                  if (!isNaN(pd.getTime())) {
                    safeDate = pd.toLocaleDateString('en-GB', { day: '2-digit', month: 'short' });
                  }
                }
              }
            }

            const acceptedCount = pool.interests.filter(i => i.status === "accepted").length;
            const maxDots = Math.min(pool.people_required, 10);

            const totalJoined = 1 + acceptedCount;
            const dynamicDivider = hasJoined ? totalJoined : totalJoined + 1;
            const pricePerHead = pool.total_price ? Math.ceil(pool.total_price / dynamicDivider) : 0;

            const baseline = pool.vehicle_type.toLowerCase() === 'cab' ? 151 : 60;
            const actualPassengers = 1 + acceptedCount;
            const actualPoolSaving = Math.round(pool.distance_km * baseline * (actualPassengers - 1));
            const potentialPassengers = 1 + pool.people_required;
            const potentialMaxSaving = Math.round(pool.distance_km * baseline * (potentialPassengers - 1));

            const estimatedMins = Math.round(pool.distance_km * 2);
            const estTimeText = estimatedMins > 60 ? `${Math.floor(estimatedMins / 60)}h ${estimatedMins % 60}m` : `${estimatedMins} mins`;

            return (
              <li key={pool.id} className="pool-card">
                <div className="pool-card-header">
                  <div className="pool-operator">
                    <div className="pool-operator-logo">{pool.vehicle_type === "Auto" ? "🛺" : "🚕"}</div>
                    <span className="pool-operator-name">{pool.creator_name || pool.creator.toUpperCase()}</span>
                  </div>
                  <div className="pool-price-badge">
                    <span className="price-val">₹{pricePerHead}</span>
                    <span className="price-unit">/head</span>
                  </div>
                </div>

                <div className="pool-route-row">
                  <div className="route-city-block route-origin">
                    <span className="route-city">{pool.origin.split(',')[0]}</span>
                    <span className="route-time-date">{safeDate}, {pool.departure_time}</span>
                  </div>

                  <div className="route-line-flight">
                    <div className="flight-dot"></div>
                    <div className="flight-curve"></div>
                    <div className="flight-icon">
                      <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>
                    </div>
                  </div>

                  <div className="route-city-block route-dest">
                    <span className="route-city">{pool.destination.split(',')[0]}</span>
                    <span className="route-time-date">Est. {estTimeText}</span>
                  </div>
                </div>

                {/* Pool Info Dropdown */}
                <div className="pool-info-toggle" onClick={() => togglePoolInfo(pool.id)}>
                  <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--brand)' }}>{expandedPools[pool.id] ? "Hide Details" : "View Details & Members"}</span>
                  <svg style={{ transform: expandedPools[pool.id] ? "rotate(180deg)" : "rotate(0deg)", transition: "transform 0.2s" }} width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--brand)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="6 9 12 15 18 9"></polyline></svg>
                </div>

                {expandedPools[pool.id] && (
                  <div className="pool-info-dropdown">
                    <div className="info-row">
                      <span>Distance:</span> <strong>{pool.distance_km} km</strong>
                    </div>
                    <div className="info-row">
                      <span>Est. CO₂ Saving:</span> <strong>{potentialMaxSaving >= 1000 ? (potentialMaxSaving / 1000).toFixed(1) + 'kg' : potentialMaxSaving + 'g'}</strong>
                    </div>
                    <div className="info-row">
                      <span>Creator Contact:</span>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <strong>{pool.creator_phone || "Not provided"}</strong>
                        {pool.creator_phone && <a href={`tel:${pool.creator_phone}`} className="call-btn" style={{ padding: '4px', borderRadius: '50%', width: '28px', height: '28px', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--brand-muted)', color: 'var(--brand)' }}>📞</a>}
                      </div>
                    </div>
                    <div className="info-row members-row" style={{ marginTop: '12px', flexDirection: 'column', alignItems: 'flex-start' }}>
                      <span style={{ marginBottom: '8px' }}>Members ({acceptedCount + 1}/{pool.people_required + 1}):</span>
                      <div className="people-icons">
                        {Array.from({ length: maxDots }).map((_, i) => (
                          i < acceptedCount ? (
                            <svg key={i} xmlns="http://www.w3.org/2000/svg" width="28" height="28" fill="var(--text-primary)" viewBox="0 0 16 16"><path d="M3 14s-1 0-1-1 1-4 6-4 6 3 6 4-1 1-1 1H3Zm5-6a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z" /></svg>
                          ) : (
                            <svg key={i} xmlns="http://www.w3.org/2000/svg" width="28" height="28" fill="var(--text-secondary)" style={{ opacity: 0.25 }} viewBox="0 0 16 16"><path d="M8 8a3 3 0 1 0 0-6 3 3 0 0 0 0 6Zm2-3a2 2 0 1 1-4 0 2 2 0 0 1 4 0Zm4 8c0 1-1 1-1 1H3s-1 0-1-1 1-4 6-4 6 3 6 4Zm-1-.004c-.001-.246-.154-.986-.832-1.664C11.516 10.68 10.289 10 8 10c-2.29 0-3.516.68-4.168 1.332-.678.678-.83 1.418-.832 1.664h10Z" /></svg>
                          )
                        ))}
                      </div>
                    </div>
                  </div>
                )}

                <div className="pool-card-footer" style={{ borderTop: expandedPools[pool.id] ? "1px dashed var(--border-light)" : "none", paddingTop: expandedPools[pool.id] ? "16px" : "8px", marginTop: "8px" }}>
                  <div className="pool-footer-actions" style={{ width: "100%" }}>
                    {isCreator ? (
                      <div className="creator-controls">
                        {pool.interests.length > 0 && (
                          <div className="interest-list">
                            <p className="interest-title">Interested Users:</p>
                            {pool.interests.map((i, idx) => {
                              const targetEmail = i.user_email || i.user_roll;
                              const displayName = i.user_name || (targetEmail ? targetEmail.split('@')[0].toUpperCase() : 'PARTICIPANT');
                              return (
                                <div key={targetEmail || idx} className="interest-item">
                                  <div className="interest-info">
                                    <span className="interest-roll">{displayName}</span>
                                    {i.user_phone && (
                                      <a href={`tel:${i.user_phone}`} className="call-btn" title="Call User" style={{ padding: '4px', borderRadius: '50%', width: '28px', height: '28px', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--brand-muted)', color: 'var(--brand)' }}>📞</a>
                                    )}
                                  </div>
                                  <div className="interest-actions">
                                    {(!i.status || i.status === "pending") && (
                                      <>
                                        <button className="status-btn accept-btn" onClick={() => handleUpdateStatus(pool.id, targetEmail, "accepted")}>Accept</button>
                                        <button className="status-btn reject-btn" onClick={() => handleUpdateStatus(pool.id, targetEmail, "rejected")}>Reject</button>
                                      </>
                                    )}
                                    {i.status === "accepted" && <span className="status-badge accepted">✓ Accepted</span>}
                                    {i.status === "rejected" && <span className="status-badge rejected">✕ Rejected</span>}
                                  </div>
                                </div>
                              );
                            })}
                          </div>
                        )}

                        <div className="creator-action-group" style={{ display: 'flex', width: '100%', gap: '12px' }}>
                          <button className="start-journey-btn" style={{ flex: 1 }} onClick={() => handleStartJourney(pool.id)}>
                            Start & Claim Points
                          </button>
                          <button className="close-pool-btn" style={{ flex: 1 }} onClick={() => handleClosePool(pool.id)}>
                            ✕ Cancel Request
                          </button>
                        </div>
                      </div>
                    ) : (
                      <div className="participant-controls">
                        {myInterest && myInterest.status === "accepted" ? (
                          <div style={{ display: 'flex', width: '100%', gap: '12px' }}>
                            <div style={{ flex: 1, padding: "10px", borderRadius: "8px", background: "var(--brand-muted)", color: "var(--brand)", textAlign: "center", display: "flex", alignItems: "center", justifyContent: "center", fontWeight: "600", fontSize: "14px", border: "1px solid var(--brand)" }}>
                              Request Accepted
                            </div>
                            <button
                              style={{ flex: 1, padding: "10px", borderRadius: "8px", border: "1px solid var(--border-strong)", background: "var(--surface-0)", color: "var(--text-primary)", fontWeight: "600", fontSize: "14px", cursor: "pointer" }}
                              onClick={() => handleToggleInterest(pool.id)}
                            >
                              Exit Pool
                            </button>
                          </div>
                        ) : myInterest && myInterest.status === "rejected" ? (
                          <div className="rejected-banner">
                            ✕ Your request was declined by the creator.
                          </div>
                        ) : (
                          <button
                            className="interest-btn"
                            style={{ width: "100%", padding: "12px", borderRadius: "8px", background: hasJoined ? "var(--surface-1)" : "var(--brand)", color: hasJoined ? "var(--text-primary)" : "#fff", fontWeight: "600", fontSize: "15px", cursor: "pointer", border: hasJoined ? "1px solid var(--border-strong)" : "none" }}
                            onClick={() => handleToggleInterest(pool.id)}
                            disabled={!hasJoined && acceptedCount >= pool.people_required}
                          >
                            {hasJoined ? 'Cancel Request' : (acceptedCount >= pool.people_required ? 'Pool is Full' : 'Request Join')}
                          </button>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
