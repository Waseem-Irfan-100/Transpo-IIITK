import { useState, useEffect, useRef } from "react";
import "./CommunitySection.css";

const API_BASE = import.meta.env.VITE_API_BASE || "/api";

async function fetchCoordinates(address) {
  if (!address) return null;
  try {
    const res = await fetch(`https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(address + ', Kerala')}&format=json&limit=1&countrycodes=in&accept-language=en`);
    const data = await res.json();
    if (data && data.length > 0) return { lat: data[0].lat, lon: data[0].lon };
  } catch (e) {}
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
  } catch (e) {}
  return 0;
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
        const res = await fetch(`https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(value + ', Kerala')}&format=json&limit=5&countrycodes=in&accept-language=en`);
        const data = await res.json();
        setSuggestions(data.map(d => d.display_name.split(',').slice(0,3).join(',')));
      } catch (e) {}
    }, 600);
    return () => clearTimeout(delay);
  }, [value]);

  return (
    <div className="community__form-group" style={{ position: "relative", flex: "1 1 150px" }}>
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
    driver_phone: ""
  });
  const [poolSubmitStatus, setPoolSubmitStatus] = useState("idle");
  const [poolSubmitError, setPoolSubmitError] = useState("");
  const [showPoolForm, setShowPoolForm] = useState(false);

  const handlePoolSubmit = async (e) => {
    e.preventDefault();
    if (!user) {
      onOpenAuth();
      return;
    }
    setPoolSubmitStatus("loading");
    setPoolSubmitError("");
    try {
      const distance_km = await fetchDistance(poolForm.origin, poolForm.destination);
      const payload = { ...poolForm, distance_km };

      const res = await fetch(`${API_BASE}/pools/?roll_number=${user.roll_number}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      
      if (res.ok) {
        setPoolSubmitStatus("success");
        setPoolForm({ origin: "IIIT Kottayam", destination: "", vehicle_type: "Auto", people_required: 3, departure_date: new Date().toISOString().split('T')[0], departure_time: "" });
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

  const handleStartJourney = async (poolId) => {
    if (!window.confirm("Confirm pool and start journey? This will award CO2 points and archive the request.")) return;
    try {
      const res = await fetch(`${API_BASE}/pools/${poolId}/start?roll_number=${user.roll_number}`, { method: "POST" });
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
      await fetch(`${API_BASE}/pools/${id}?roll_number=${user.roll_number}`, { method: "DELETE" });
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
    } catch (e) {}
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
          const otherNewPools = newPools.filter(p => !user || p.creator.toLowerCase() !== user.roll_number.toLowerCase());
          
          if (otherNewPools.length > 0) {
            const p = otherNewPools[0];
            setToastMsg(`🔔 New Pool: Someone is going from ${p.origin} to ${p.destination}!`);
            setTimeout(() => setToastMsg(null), 6000);
          }
          
          // Check if someone joined my pool
          if (user) {
            const myPrevPools = prev.filter(p => p.creator.toLowerCase() === user.roll_number.toLowerCase());
            const myNewPools = data.filter(p => p.creator.toLowerCase() === user.roll_number.toLowerCase());
            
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

  const handleToggleInterest = async (poolId) => {
    if (!user) {
      onOpenAuth();
      return;
    }
    
    // Optimistic update
    const roll = user.roll_number.toLowerCase();
    
    setPools(prev => prev.map(p => {
      if (p.id !== poolId) return p;
      const hasInterest = p.interests.some(i => i.user_roll === roll);
      
      const newInterests = hasInterest 
        ? p.interests.filter(i => i.user_roll !== roll)
        : [...p.interests, { id: Date.now(), user_roll: roll, status: "pending", joined_at: new Date().toISOString() }];
        
      return { ...p, interests: newInterests };
    }));

    try {
      await fetch(`${API_BASE}/pools/${poolId}/interest?roll_number=${roll}`, {
        method: "POST"
      });
      fetchPools();
    } catch (e) {
      // ignore
    }
  };

  const handleUpdateStatus = async (poolId, userRoll, status) => {
    try {
      // Optimistic update
      setPools(prev => prev.map(p => {
        if (p.id !== poolId) return p;
        return {
          ...p,
          interests: p.interests.map(i => i.user_roll === userRoll ? { ...i, status } : i)
        };
      }));

      await fetch(`${API_BASE}/pools/${poolId}/interest/${userRoll}?roll_number=${user.roll_number}`, {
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
      <div className="community-hero">
        <h2>👥 Community Pool</h2>
        <p>Save fuel and money by traveling collectively.</p>
      </div>

      <div className="create-pool-banner">
        <h3>Heading somewhere? Start a pool!</h3>
        <p style={{ margin: 0, opacity: 0.9 }}>Create a request and let others join you.</p>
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

      {showPoolForm && (
        <form className="community__report-form" onSubmit={handlePoolSubmit} style={{ marginBottom: "32px", background: "var(--surface-0)", padding: "24px", borderRadius: "16px", border: "1px solid var(--border-light)", boxShadow: "0 8px 30px rgba(0,0,0,0.06)" }}>
          <h4 style={{ margin: "0 0 20px 0", fontSize: "18px", color: "var(--text-primary)" }}>Start a New Pool</h4>
          <div style={{ display: "flex", gap: "16px", flexWrap: "wrap", marginBottom: "16px" }}>
            <LocationInput 
              label="From (Origin)" 
              value={poolForm.origin} 
              onChange={val => setPoolForm(f => ({...f, origin: val}))} 
              required 
              placeholder="e.g. IIIT Kottayam" 
            />
            <LocationInput 
              label="To (Destination)" 
              value={poolForm.destination} 
              onChange={val => setPoolForm(f => ({...f, destination: val}))} 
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
              <input type="date" className="community__input" value={poolForm.departure_date} onChange={e => setPoolForm(f => ({...f, departure_date: e.target.value}))} required min={new Date().toISOString().split('T')[0]} />
            </div>
            <div className="community__form-group" style={{ flex: "1 1 120px" }}>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--text-secondary)", marginBottom: "6px", textTransform: "uppercase", letterSpacing: "0.5px" }}>Time</label>
              <input type="time" className="community__input" value={poolForm.departure_time} onChange={e => setPoolForm(f => ({...f, departure_time: e.target.value}))} required />
            </div>
            <div className="community__form-group" style={{ flex: "1 1 100px" }}>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--text-secondary)", marginBottom: "6px", textTransform: "uppercase", letterSpacing: "0.5px" }}>Required</label>
              <input type="number" className="community__input" min="1" max={poolForm.vehicle_type === "Auto" ? 4 : 8} value={poolForm.people_required} onChange={e => setPoolForm(f => ({...f, people_required: parseInt(e.target.value)}))} required />
            </div>
            <div className="community__form-group" style={{ flex: "1 1 100%", marginTop: "12px" }}>
              <label style={{ display: "block", fontSize: "11px", fontWeight: "700", color: "var(--text-secondary)", marginBottom: "6px", textTransform: "uppercase", letterSpacing: "0.5px" }}>Driver Phone (Optional)</label>
              <input type="tel" className="community__input" placeholder="e.g. 9876543210" value={poolForm.driver_phone} onChange={e => setPoolForm(f => ({...f, driver_phone: e.target.value}))} />
            </div>
          </div>
          {poolSubmitError && <p style={{ color: "var(--error-light)", margin: "0 0 16px 0", fontSize: "14px", padding: "12px", background: "var(--error-bg)", borderRadius: "8px" }}>{poolSubmitError}</p>}
          <button type="submit" className="create-pool-btn" style={{ width: "100%", padding: "14px", fontSize: "15px", borderRadius: "10px" }} disabled={poolSubmitStatus === "loading"}>
            {poolSubmitStatus === "loading" ? "Calculating Distance & Creating..." : "Start Pool Request"}
          </button>
          {poolSubmitStatus === "success" && <p style={{ color: "var(--signal-success-text)", marginTop: "12px", fontSize: "14px", textAlign: "center", fontWeight: "600" }}>Pool created successfully! 🌱</p>}
        </form>
      )}

      {loading && pools.length === 0 ? (
        <div style={{ textAlign: "center", padding: "40px" }}>Loading active pools...</div>
      ) : pools.length === 0 ? (
        <div className="pool-empty">
          <h4>No Active Pools</h4>
          <p>There are no open pool requests right now. Be the first to create one!</p>
        </div>
      ) : (
        <ul className="pool-list">
          {pools.map(pool => {
            const isCreator = user && user.roll_number.toLowerCase() === pool.creator.toLowerCase();
            const myInterest = user ? pool.interests.find(i => i.user_roll === user.roll_number.toLowerCase()) : null;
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
                  // Assume DD-MM-YYYY or DD/MM/YYYY
                  const pd = new Date(`${parts[2]}-${parts[1]}-${parts[0]}`);
                  if (!isNaN(pd.getTime())) {
                    safeDate = pd.toLocaleDateString('en-GB', { day: '2-digit', month: 'short' });
                  }
                }
              }
            }
            
            // Only accepted interests take up a slot
            const acceptedCount = pool.interests.filter(i => i.status === "accepted").length;
            const maxDots = Math.min(pool.people_required, 10);
            
            // Dynamic CO2 Logic
            const baseline = pool.vehicle_type.toLowerCase() === 'cab' ? 151 : 60;
            const actualPassengers = 1 + acceptedCount;
            const actualPoolSaving = Math.round(pool.distance_km * baseline * (actualPassengers - 1));
            const potentialPassengers = 1 + pool.people_required;
            const potentialMaxSaving = Math.round(pool.distance_km * baseline * (potentialPassengers - 1));

            return (
              <li key={pool.id} className="pool-card">
                <div className="pool-card-header">
                  <div className="pool-meta">
                    <span className="pool-badge">{pool.vehicle_type}</span>
                    <span className="pool-time">{pool.departure_time}</span>
                    <span className="pool-date">{safeDate}</span>
                  </div>
                  
                  <div className="pool-route">
                    <div className="route-point">
                      <div className="route-dot origin-dot"></div>
                      <span className="route-text origin-text">{pool.origin}</span>
                    </div>
                    <div className="route-line-wrapper">
                      <div className="route-line-horizontal"></div>
                    </div>
                    <div className="route-point">
                      <div className="route-dot dest-dot"></div>
                      <span className="route-text dest-text">{pool.destination}</span>
                    </div>
                  </div>
                  
                  {pool.distance_km > 0 && (
                    <div className="pool-saving">
                      <div className="pool-saving-actual">🌱 Actual CO₂ Saved: {actualPoolSaving >= 1000 ? (actualPoolSaving / 1000).toFixed(1) + ' kg' : actualPoolSaving + ' g'}</div>
                      <div className="pool-saving-potential">Potential Saving if full: {potentialMaxSaving >= 1000 ? (potentialMaxSaving / 1000).toFixed(1) + ' kg' : potentialMaxSaving + ' g'}</div>
                    </div>
                  )}
                </div>
                
                <div className="pool-body">
                  <div className="pool-stats">
                    <div className="pool-progress">
                      <div className="progress-dots">
                        {Array.from({ length: maxDots }).map((_, i) => (
                          <div key={i} className={`progress-dot ${i < acceptedCount ? 'filled' : ''}`} />
                        ))}
                      </div>
                      <span className="progress-text">
                        {acceptedCount} / {pool.people_required} joined
                      </span>
                    </div>
                  </div>
                  
                  {isCreator ? (
                    <div className="creator-controls">
                      {pool.interests.length > 0 && (
                        <div className="interest-list">
                          <p className="interest-title">Interested Users:</p>
                          {pool.interests.map(i => (
                            <div key={i.user_roll} className="interest-item">
                              <div className="interest-info">
                                <span className="interest-roll">{i.user_name || i.user_roll.toUpperCase()}</span>
                                {i.user_phone && (
                                  <a href={`tel:${i.user_phone}`} className="call-btn" title="Call User">📞</a>
                                )}
                              </div>
                              <div className="interest-actions">
                                {(!i.status || i.status === "pending") && (
                                  <>
                                    <button className="status-btn accept-btn" onClick={() => handleUpdateStatus(pool.id, i.user_roll, "accepted")}>Accept</button>
                                    <button className="status-btn reject-btn" onClick={() => handleUpdateStatus(pool.id, i.user_roll, "rejected")}>Reject</button>
                                  </>
                                )}
                                {i.status === "accepted" && <span className="status-badge accepted">✓ Accepted</span>}
                                {i.status === "rejected" && <span className="status-badge rejected">✕ Rejected</span>}
                              </div>
                            </div>
                          ))}
                        </div>
                      )}
                      
                      <div className="creator-action-group">
                        <button className="start-journey-btn" onClick={() => handleStartJourney(pool.id)}>
                          🚀 Start Journey & Claim Points
                        </button>
                        <button className="close-pool-btn" onClick={() => handleClosePool(pool.id)}>
                          ✕ Cancel Pool Request
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div className="participant-controls">
                      <div style={{marginBottom: "12px", textAlign: "center", fontSize: "13px"}}>
                        <span style={{color: "var(--text-secondary)"}}>Creator: </span>
                        <strong>{pool.creator_name || pool.creator.toUpperCase()}</strong>
                        {pool.creator_phone && (
                          <a href={`tel:${pool.creator_phone}`} className="call-btn" style={{marginLeft: "8px"}} title="Call Creator">📞 Call</a>
                        )}
                      </div>
                      {myInterest && myInterest.status === "accepted" ? (
                        <div className="confirmed-banner">
                          ✓ You are confirmed as a travel partner!
                        </div>
                      ) : myInterest && myInterest.status === "rejected" ? (
                        <div className="rejected-banner">
                          ✕ Your request was declined by the creator.
                        </div>
                      ) : (
                        <button 
                          className={`interest-btn ${hasJoined ? 'is-interested' : ''}`}
                          onClick={() => handleToggleInterest(pool.id)}
                          disabled={!hasJoined && acceptedCount >= pool.people_required}
                        >
                          {hasJoined ? 'Cancel Interest' : (acceptedCount >= pool.people_required ? 'Pool is Full' : '👋 Im Interested!')}
                        </button>
                      )}
                    </div>
                  )}
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
