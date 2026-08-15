import { useState, useEffect } from "react";
import "./AutoCabSection.css";

const API_BASE = import.meta.env.VITE_API_BASE || "/api";

const FALLBACK_AUTOS = [
  // ── IIIT Auto Stand ──
  { id: 1, name: "Aji P N", phone: "9447130645", stand_location: "IIITK Gate", is_verified: true },
  { id: 2, name: "Binoy KC", phone: "9447140798", stand_location: "IIITK Gate", is_verified: true },
  { id: 3, name: "Binoy KC (Alt)", phone: "9495660798", stand_location: "IIITK Gate", is_verified: true },
  { id: 4, name: "Biju VT", phone: "9846173459", stand_location: "IIITK Gate", is_verified: true },
  { id: 5, name: "Saju", phone: "9072818538", stand_location: "IIITK Gate", is_verified: true },

  // ── Valavoor Town Auto Stand ──
  { id: 6, name: "Vinod (Kochay)", phone: "9446822167", stand_location: "Valavoor", is_verified: true },
  { id: 7, name: "Nixon", phone: "9961396019", stand_location: "Valavoor", is_verified: true },
  { id: 8, name: "Prakashan", phone: "9400858545", stand_location: "Valavoor", is_verified: true },
  { id: 9, name: "Rameshan", phone: "9744839854", stand_location: "Valavoor", is_verified: true },
  { id: 10, name: "Saju George", phone: "9747252606", stand_location: "Valavoor", is_verified: true },
  { id: 11, name: "Benny", phone: "9446922020", stand_location: "Valavoor", is_verified: true },
  { id: 12, name: "Bineesh", phone: "9447869598", stand_location: "Valavoor", is_verified: true },
  { id: 13, name: "Aneesh", phone: "9946324943", stand_location: "Valavoor", is_verified: true },
  { id: 14, name: "Biju (Chinnu)", phone: "9495381293", stand_location: "Valavoor", is_verified: true },
  { id: 15, name: "Manoj", phone: "9446604861", stand_location: "Valavoor", is_verified: true },
  { id: 16, name: "Joymon", phone: "9447516617", stand_location: "Valavoor", is_verified: true },
  { id: 17, name: "Anto", phone: "6235451311", stand_location: "Valavoor", is_verified: true },
  { id: 18, name: "Binu", phone: "9447809645", stand_location: "Valavoor", is_verified: true },
  { id: 19, name: "Sudheer (Vinod)", phone: "8075997181", stand_location: "Valavoor", is_verified: true },
  { id: 20, name: "Joy", phone: "7560964081", stand_location: "Valavoor", is_verified: true },
  { id: 21, name: "Rajappan", phone: "6238707314", stand_location: "Valavoor", is_verified: true },
  { id: 22, name: "Thankachan", phone: "8943480337", stand_location: "Valavoor", is_verified: true },
  { id: 23, name: "Reji (Keltron)", phone: "8281045331", stand_location: "Valavoor", is_verified: true },
  { id: 24, name: "Joby", phone: "9747189470", stand_location: "Valavoor", is_verified: true },
  { id: 25, name: "Sujeev", phone: "9495334208", stand_location: "Valavoor", is_verified: true },
  { id: 26, name: "Nishanth", phone: "6238995977", stand_location: "Valavoor", is_verified: true },
  { id: 27, name: "Rajesh", phone: "6282898849", stand_location: "Valavoor", is_verified: true },
  { id: 28, name: "Rajesh Kollathu", phone: "8086994922", stand_location: "Valavoor", is_verified: true },
  { id: 29, name: "Raji", phone: "8086941235", stand_location: "Valavoor", is_verified: true },
  { id: 30, name: "Shaji", phone: "9744840154", stand_location: "Valavoor", is_verified: true },
  { id: 31, name: "Mohanan", phone: "7902304783", stand_location: "Valavoor", is_verified: true },

  // ── Nechipuzhoor Auto Stand ──
  { id: 32, name: "Baby", phone: "9605269961", stand_location: "Nechipuzhoor", is_verified: true },
  { id: 33, name: "Shine", phone: "9747146002", stand_location: "Nechipuzhoor", is_verified: true },
  { id: 34, name: "Sanu", phone: "9656152403", stand_location: "Nechipuzhoor", is_verified: true },
  { id: 35, name: "Bibin", phone: "8921660427", stand_location: "Nechipuzhoor", is_verified: true },
  { id: 36, name: "Biju", phone: "7510672732", stand_location: "Nechipuzhoor", is_verified: true },
  { id: 37, name: "Ajimon", phone: "9961406071", stand_location: "Nechipuzhoor", is_verified: true },
  { id: 38, name: "Appachan", phone: "9961588158", stand_location: "Nechipuzhoor", is_verified: true },

  // ── Veranal Auto Stand ──
  { id: 39, name: "Siby", phone: "9961243187", stand_location: "Veranal", is_verified: true },
  { id: 40, name: "Aaliparamban", phone: "9747856658", stand_location: "Veranal", is_verified: true },
  { id: 41, name: "Renjith", phone: "9645034173", stand_location: "Veranal", is_verified: true },
  { id: 42, name: "Ananthan", phone: "9495234721", stand_location: "Veranal", is_verified: true },

  // ── Kottayam Stand ──
  { id: 43, name: "Shahul (Kottayam Stand)", phone: "7907379578", stand_location: "Pala", is_verified: true },
  { id: 44, name: "Ramesh Chandra (Kottayam Stand)", phone: "6282281821", stand_location: "Pala", is_verified: true }
];

const FALLBACK_CABS = [
  { id: 101, name: "Jose Prakash", phone: "9447197386", vehicle_type: "Taxi / Cab", base_location: "Pala", notes: "JP Travels — Airport, Station & outstation trips" },
  { id: 102, name: "Renjith", phone: "9447612905", vehicle_type: "Taxi / Cab", base_location: "Pala", notes: "KC Travels — Available for all routes" },
  { id: 103, name: "Sajeev", phone: "9496161737", vehicle_type: "Taxi / Cab", base_location: "Pala", notes: "Pala Taxi — Local & outstation" },
  { id: 104, name: "Prasad", phone: "9645999699", vehicle_type: "Taxi / Cab", base_location: "Pala", notes: "Panackan Taxi — Group & outstation" },
  { id: 105, name: "Taxi Eldho", phone: "9744276878", vehicle_type: "Taxi / Cab", base_location: "Pala", notes: "Available for campus pickups & drops" },
  { id: 106, name: "Anzar", phone: "9567031801", vehicle_type: "Taxi / Cab", base_location: "Pala", notes: "Anzar Cab Services — Flexible & reliable" },
  { id: 107, name: "Aji", phone: "7902323808", vehicle_type: "Taxi / Cab", base_location: "Pala", notes: "Aji Cab Services — Campus pickups & outstation" },
  { id: 108, name: "Jijo", phone: "9846979793", vehicle_type: "Taxi / Cab", base_location: "Pala", notes: "Jijo Cab Services — Available for local & outstation trips" },
  { id: 109, name: "Ajmal", phone: "7594837576", vehicle_type: "Taxi / Cab", base_location: "Pala", notes: "Ajmal Cab Services — Campus pickups & local travel" },
  { id: 110, name: "Nazar KH", phone: "7907819761", vehicle_type: "Taxi/Cab", base_location: "Pala", notes: "Taxi on the Spot Services — Available for all routes" },
];

let cachedAutos = null;
let cachedCabs = null;
let cachedPendingFeedbacks = null;

export function AutoSection({ user, onOpenAuth, onUserRefresh }) {
  const [autos, setAutos] = useState(() => cachedAutos || FALLBACK_AUTOS);
  const [pendingFeedbacks, setPendingFeedbacks] = useState(() => cachedPendingFeedbacks || []);
  const [pendingFeedbackGroups, setPendingFeedbackGroups] = useState([]);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState("directory"); // 'directory' | 'suggest' | 'admin'
  const [standFilter, setStandFilter] = useState("All");

  // Suggest form state
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [stand, setStand] = useState("IIITK Gate");
  const [submitStatus, setSubmitStatus] = useState("idle");

  const fetchAutos = async () => {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 2000);
      const res = await fetch(`${API_BASE}/autos/`, { signal: controller.signal });
      clearTimeout(timeoutId);
      if (res.ok) {
        const data = await res.json();
        const existingPhones = new Set(data.map(item => item.phone));
        const fallbacksToAdd = FALLBACK_AUTOS.filter(item => !existingPhones.has(item.phone));
        const merged = [...data, ...fallbacksToAdd];
        cachedAutos = merged;
        setAutos(merged);
      }
    } catch {
      // Keep displaying fallback or cached autos instantly without delay
    } finally {
      setLoading(false);
    }
  };

  const fetchAdminQueue = async () => {
    if (!user?.token) return;
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 2000);
      const res = await fetch(`${API_BASE}/admin/pending/`, {
        signal: controller.signal,
        headers: { "Authorization": `Bearer ${user.token}` }
      });
      clearTimeout(timeoutId);
      if (res.ok) {
        const data = await res.json();
        cachedPendingFeedbacks = data.feedbacks || [];
        setPendingFeedbacks(cachedPendingFeedbacks);
        setPendingFeedbackGroups(data.feedback_groups || []);
      }
    } catch {
      // Ignore fallback errors
    }
  };

  useEffect(() => {
    fetchAutos();
    fetchAdminQueue();
  }, []);

  const [submitError, setSubmitError] = useState("");

  const handleSuggest = async (e) => {
    e.preventDefault();
    if (!name.trim() || !phone.trim()) return;
    setSubmitError("");
    if (autos.some(a => a.phone.replace(/[^0-9]/g, "") === phone.trim().replace(/[^0-9]/g, ""))) {
      setSubmitError("This contact number is already registered.");
      return;
    }
    setSubmitStatus("loading");
    try {
      const res = await fetch(`${API_BASE}/autos/request/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: name.trim(),
          phone: phone.trim(),
          stand_location: stand,
          submitted_by: user ? user.roll_number : null,
        }),
      });
      if (res.ok) {
        const newAuto = await res.json();
        setAutos((prev) => [newAuto, ...prev]);
        setSubmitStatus("success");
        setName("");
        setPhone("");
        if (onUserRefresh) onUserRefresh();
        setTimeout(() => setSubmitStatus("idle"), 3000);
      } else {
        const err = await res.json().catch(() => ({}));
        if (res.status === 409) {
          throw new Error(err.detail?.message || "This contact is already registered.");
        }
        if (res.status === 429) {
          throw new Error("Too many requests. Please wait a minute before trying again.");
        }
        throw new Error("Failed to submit suggestion.");
      }
    } catch (error) {
      if (error.message.includes("Failed to fetch")) {
        // Fallback for offline mode
        const localNew = {
          id: Date.now(),
          name: name.trim(),
          phone: phone.trim(),
          stand_location: stand,
          submitted_by: user ? user.roll_number : null,
          is_verified: false,
        };
        setAutos((prev) => [localNew, ...prev]);
        setSubmitStatus("success");
        setName("");
        setPhone("");
        setTimeout(() => setSubmitStatus("idle"), 3000);
      } else {
        setSubmitStatus("idle");
        setSubmitError(error.message);
      }
    }
  };

  const handleVerifyAuto = async (id) => {
    if (!user?.token) return;
    try {
      await fetch(`${API_BASE}/autos/${id}/verify`, {
        method: "PUT",
        headers: { "Authorization": `Bearer ${user.token}` }
      });
      setAutos((prev) => prev.map((item) => (item.id === id ? { ...item, is_verified: true } : item)));
      if (onUserRefresh) onUserRefresh();
    } catch {
      setAutos((prev) => prev.map((item) => (item.id === id ? { ...item, is_verified: true } : item)));
    }
  };

  const handleRejectAuto = async (id) => {
    if (!user?.token) return;
    try {
      await fetch(`${API_BASE}/autos/${id}`, {
        method: "DELETE",
        headers: { "Authorization": `Bearer ${user.token}` }
      });
      setAutos((prev) => prev.filter((item) => item.id !== id));
    } catch {
      setAutos((prev) => prev.filter((item) => item.id !== id));
    }
  };

  const handleVerifyFeedback = async (id) => {
    if (!user?.token) return;
    try {
      await fetch(`${API_BASE}/feedback/${id}/verify`, {
        method: "PUT",
        headers: { "Authorization": `Bearer ${user.token}` }
      });
      setPendingFeedbacks((prev) => prev.filter((item) => item.id !== id));
      if (onUserRefresh) onUserRefresh();
    } catch {
      setPendingFeedbacks((prev) => prev.filter((item) => item.id !== id));
    }
  };

  const handleRejectFeedback = async (id) => {
    if (!user?.token) return;
    try {
      await fetch(`${API_BASE}/feedback/${id}`, {
        method: "DELETE",
        headers: { "Authorization": `Bearer ${user.token}` }
      });
      setPendingFeedbacks((prev) => prev.filter((item) => item.id !== id));
    } catch {
      setPendingFeedbacks((prev) => prev.filter((item) => item.id !== id));
      setPendingFeedbacks((prev) => prev.filter((item) => item.id !== id));
    }
  };

  const handleReportNoWA = async (id, isCab = false) => {
    if (!window.confirm("Are you sure this contact doesn't have WhatsApp?")) return;
    try {
      await fetch(`${API_BASE}/${isCab ? 'cabs' : 'autos'}/${id}/report-no-wa`, { method: "POST" });
      if (isCab) {
        // Cabs handled separately in CabSection
      } else {
        setAutos(prev => prev.map(a => a.id === id ? { ...a, has_whatsapp: false } : a));
      }
    } catch {
      // ignore
    }
  };

  const verifiedAutos = autos.filter((a) => a.is_verified);
  const pendingAutos = autos.filter((a) => !a.is_verified);
  const totalPendingCount = pendingAutos.length + pendingFeedbackGroups.reduce((acc, g) => acc + g.requests.length, 0);

  const stands = ["All", "IIITK Gate", "Valavoor", "Nechipuzhoor", "Veranal", "Pala"];
  const displayedAutos = standFilter === "All"
    ? verifiedAutos
    : verifiedAutos.filter((a) => a.stand_location === standFilter);

  return (
    <div className="autocab-wrap">
      <div className="autocab-hero">
        <div className="autocab-hero__content">
          <h2>🛺 Verified Auto Contacts</h2>
          <p>Instant connects with campus auto drivers. All public contacts are community verified.</p>
        </div>
        <div className="autocab-hero__actions">
          <button
            className={`autocab-btn-tab ${activeTab === "directory" ? "is-active" : ""}`}
            onClick={() => setActiveTab("directory")}
          >
            📋 Directory ({verifiedAutos.length})
          </button>
          <button
            className={`autocab-btn-tab ${activeTab === "suggest" ? "is-active" : ""}`}
            onClick={() => {
              if (!user && onOpenAuth) {
                onOpenAuth();
                return;
              }
              setActiveTab("suggest");
            }}
          >
            ➕ Suggest Auto
          </button>
          {user && user.is_admin && (
            <button
              className={`autocab-btn-tab autocab-btn-tab--admin ${activeTab === "admin" ? "is-active" : ""}`}
              onClick={() => {
                fetchAdminQueue();
                setActiveTab("admin");
              }}
            >
              🛡️ Admin Queue {totalPendingCount > 0 && <span className="admin-badge">{totalPendingCount}</span>}
            </button>
          )}
        </div>
      </div>

      {activeTab === "directory" && (
        <div className="directory-view">
          <div className="filter-pills">
            <span className="filter-label">Filter Stand:</span>
            {stands.map((st) => {
              const count = st === "All"
                ? verifiedAutos.length
                : verifiedAutos.filter((a) => a.stand_location === st).length;
              return (
                <button
                  key={st}
                  className={`pill-btn ${standFilter === st ? "is-active" : ""}`}
                  onClick={() => setStandFilter(st)}
                >
                  {st} ({count})
                </button>
              );
            })}
          </div>

          {displayedAutos.length === 0 ? (
            <div className="empty-state">No verified autos available at {standFilter} stand right now.</div>
          ) : (
            <ul className="autocab-list" key={standFilter}>
              {displayedAutos.map((auto) => (
                <li key={auto.id} className="autocab-card">
                  <div className="card-info">
                    <span className="stand-tag">📍 {auto.stand_location} Stand</span>
                    <h4 className="driver-name">{auto.name}</h4>
                    <span className="driver-phone">{auto.phone}</span>
                  </div>
                  <div className="card-actions">
                    <a href={`tel:${auto.phone}`} className="action-btn action-btn--round action-btn--call" aria-label="Call Now" title="Call Now">
                      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"></path></svg>
                    </a>
                    {auto.has_whatsapp !== false && (
                      <div className="wa-container">
                        <a
                          href={`https://wa.me/${auto.phone.replace(/[^0-9]/g, "").length === 10 ? '91' + auto.phone.replace(/[^0-9]/g, "") : auto.phone.replace(/[^0-9]/g, "")}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="action-btn action-btn--round action-btn--wa-round"
                          aria-label="WhatsApp" title="WhatsApp"
                        >
                          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="currentColor" stroke="none"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>
                        </a>
                        <button className="report-wa-btn" onClick={() => handleReportNoWA(auto.id, false)} title="Report if this number doesn't have WhatsApp">No WA?</button>
                      </div>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {activeTab === "suggest" && (
        <div className="suggest-card">
          <h3>➕ Suggest an Auto Number for Verification</h3>
          <p className="suggest-desc">
            Know a reliable driver around campus? Submit their number here. Our team will verify and add them to the public list!
          </p>

          {submitStatus === "success" ? (
            <div className="suggest-success">
              <span className="success-icon">✓</span>
              <h4>Thank you!</h4>
              <p>Your recommendation has been submitted to the Admin Verification Queue.</p>
              <button className="reset-btn" onClick={() => setSubmitStatus("idle")}>Submit Another</button>
            </div>
          ) : (
            <form className="suggest-form" onSubmit={handleSuggest}>
              {submitError && <div className="auth-error-banner" style={{ marginBottom: "15px" }}><span>!</span> {submitError}</div>}
              <div className="form-row">
                <label>Driver Name *</label>
                <input
                  type="text"
                  placeholder="e.g. Ramesh (Early Morning Drops)"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>
              <div className="form-row">
                <label>Phone Number</label>
                <input
                  type="tel"
                  placeholder="+91 98765 43210"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  required
                />
              </div>
              <div className="form-row">
                <label>Primary Stand Location</label>
                <select value={stand} onChange={(e) => setStand(e.target.value)}>
                  <option value="IIITK Gate">IIITK Gate</option>
                  <option value="Valavoor">Valavoor Stand</option>
                  <option value="Nechipuzhoor">Nechipuzhoor Stand</option>
                  <option value="Veranal">Veranal Stand</option>
                  <option value="Pala">Pala Town</option>
                </select>
              </div>
              <button type="submit" className="submit-auto-btn" disabled={submitStatus === "loading"}>
                {submitStatus === "loading" ? "Submitting..." : "Send for Team Verification 🚀"}
              </button>
            </form>
          )}
        </div>
      )}

      {activeTab === "admin" && (
        <div className="admin-queue">
          <div className="admin-head">
            <h3>🛡️ Centralized Admin Verification Hub</h3>
            <p>Review and approve auto contact suggestions and timing corrections submitted by campus contributors.</p>
          </div>

          {(pendingAutos.length === 0 && pendingFeedbacks.length === 0) ? (
            <div className="empty-state">🎉 Clean inbox! No pending auto numbers or timing corrections waiting for verification.</div>
          ) : (
            <>
              {pendingAutos.length > 0 && (
                <div style={{ marginTop: "1.5rem" }}>
                  <h4 style={{ marginBottom: "0.75rem", color: "var(--text-primary)" }}>🛺 Unverified Auto Proposals ({pendingAutos.length})</h4>
                  <ul className="autocab-list">
                    {pendingAutos.map((auto) => (
                      <li key={auto.id} className="autocab-card autocab-card--pending">
                        <div className="card-info">
                          <span className="stand-tag stand-tag--pending">⏳ Pending Review · {auto.stand_location}</span>
                          <h4 className="driver-name">{auto.name}</h4>
                          <span className="driver-phone">{auto.phone}</span>
                          <span className="contributor-badge">
                            👤 Contributed by: <strong>{auto.submitted_by || "Anonymous"}</strong>
                          </span>
                        </div>
                        <div className="card-actions">
                          <button onClick={() => handleVerifyAuto(auto.id)} className="admin-btn admin-btn--verify">
                            ✓ Verify & Approve
                          </button>
                          <button onClick={() => handleRejectAuto(auto.id)} className="admin-btn admin-btn--reject">
                            ✕ Reject
                          </button>
                        </div>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {pendingFeedbackGroups.length > 0 && (
                <div style={{ marginTop: "1.5rem" }}>
                  <h4 style={{ marginBottom: "0.75rem", color: "var(--text-primary)" }}>🚌 Pending Timing Corrections ({pendingFeedbackGroups.reduce((acc, g) => acc + g.requests.length, 0)})</h4>
                  <ul className="autocab-list">
                    {pendingFeedbackGroups.map((group) => (
                      <li key={group.bus_key} className="autocab-card autocab-card--pending" style={{ flexDirection: "column", alignItems: "stretch", gap: "12px" }}>
                        <div className="card-info" style={{ borderBottom: "1px solid var(--border)", paddingBottom: "12px" }}>
                          <span className="stand-tag stand-tag--pending">⏱️ {group.stop_from} · {group.bus_time} ({group.operator || "Bus"})</span>
                        </div>
                        <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
                          {group.requests.map(fb => (
                            <div key={fb.id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", background: "var(--surface-1)", padding: "10px", borderRadius: "8px" }}>
                              <div>
                                <p style={{ fontSize: "14px", margin: "0 0 4px", color: "var(--text-primary)", fontWeight: "500" }}>
                                  &ldquo;{fb.comment}&rdquo;
                                </p>
                                <span className="contributor-badge">
                                  👤 Contributed by: <strong>{fb.submitted_by || "Anonymous"}</strong>
                                </span>
                              </div>
                              <div className="card-actions" style={{ marginTop: 0 }}>
                                <button onClick={() => {
                                  handleVerifyFeedback(fb.id);
                                  setPendingFeedbackGroups(prev => prev.map(g => g.bus_key === group.bus_key ? { ...g, requests: g.requests.filter(r => r.id !== fb.id) } : g).filter(g => g.requests.length > 0));
                                }} className="admin-btn admin-btn--verify">
                                  ✓ Verify & Approve
                                </button>
                                <button onClick={() => {
                                  handleRejectFeedback(fb.id);
                                  setPendingFeedbackGroups(prev => prev.map(g => g.bus_key === group.bus_key ? { ...g, requests: g.requests.filter(r => r.id !== fb.id) } : g).filter(g => g.requests.length > 0));
                                }} className="admin-btn admin-btn--reject">
                                  ✕ Reject
                                </button>
                              </div>
                            </div>
                          ))}
                        </div>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </>
          )}
        </div>
      )}
    </div>
  );
}

export function CabSection({ user, onOpenAuth, onUserRefresh }) {
  const [cabs, setCabs] = useState(() => cachedCabs || FALLBACK_CABS.map(c => ({ ...c, is_verified: c.is_verified !== false })));
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState("directory"); // 'directory' | 'suggest' | 'admin'

  // Suggest Cab form state
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [vehicleType, setVehicleType] = useState("Sedan / Taxi");
  const [baseLocation, setBaseLocation] = useState("Pala");
  const [notes, setNotes] = useState("");
  const [submitStatus, setSubmitStatus] = useState("idle");
  const [submitError, setSubmitError] = useState("");

  useEffect(() => {
    const fetchCabs = async () => {
      try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 2000);
        const res = await fetch(`${API_BASE}/cabs/`, { signal: controller.signal });
        clearTimeout(timeoutId);
        if (res.ok) {
          const data = await res.json();
          const existingPhones = new Set(data.map(item => item.phone));
          const fallbacksToAdd = FALLBACK_CABS.filter(item => !existingPhones.has(item.phone)).map(c => ({ ...c, is_verified: c.is_verified !== false }));
          const merged = [...data, ...fallbacksToAdd];
          cachedCabs = merged;
          setCabs(merged);
        }
      } catch {
        // Keep displaying fallback cabs instantly without delay
      } finally {
        setLoading(false);
      }
    };
    fetchCabs();
  }, []);

  const handleSuggest = async (e) => {
    e.preventDefault();
    if (!name.trim() || !phone.trim()) return;
    const phoneClean = phone.trim().replace(/[^0-9]/g, "");
    if (phoneClean.length < 10) {
      setSubmitError("Please enter a valid 10-digit phone number.");
      return;
    }
    setSubmitError("");
    if (cabs.some(c => c.phone.replace(/[^0-9]/g, "") === phoneClean)) {
      setSubmitError("This contact number is already registered.");
      return;
    }
    setSubmitStatus("loading");
    try {
      const res = await fetch(`${API_BASE}/cabs/request/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: name.trim(),
          phone: phone.trim(),
          vehicle_type: vehicleType,
          base_location: baseLocation,
          notes: notes.trim() || "Available for campus trips",
          submitted_by: user ? user.roll_number : null,
        }),
      });
      if (res.ok) {
        const newCab = await res.json();
        setCabs((prev) => [newCab, ...prev]);
        setSubmitStatus("success");
        setName("");
        setPhone("");
        setNotes("");
        if (onUserRefresh) onUserRefresh();
        setTimeout(() => setSubmitStatus("idle"), 3000);
      } else {
        throw new Error();
      }
    } catch {
      const localNew = {
        id: Date.now(),
        name: name.trim(),
        phone: phone.trim(),
        vehicle_type: vehicleType,
        base_location: baseLocation,
        notes: notes.trim() || "Available for campus trips",
        submitted_by: user ? user.roll_number : null,
        is_verified: false,
      };
      setCabs((prev) => [localNew, ...prev]);
      setSubmitStatus("success");
      setName("");
      setPhone("");
      setNotes("");
      if (onUserRefresh) onUserRefresh();
      setTimeout(() => setSubmitStatus("idle"), 3000);
    }
  };

  const handleReportNoWA = async (id) => {
    if (!window.confirm("Are you sure this contact doesn't have WhatsApp?")) return;
    try {
      await fetch(`${API_BASE}/cabs/${id}/report-no-wa`, { method: "POST" });
      setCabs(prev => prev.map(c => c.id === id ? { ...c, has_whatsapp: false } : c));
    } catch {
      // ignore
    }
  };

  const handleVerifyCab = async (id) => {
    if (!user?.token) return;
    try {
      await fetch(`${API_BASE}/cabs/${id}/verify`, {
        method: "PUT",
        headers: { "Authorization": `Bearer ${user.token}` }
      });
      setCabs((prev) => prev.map((item) => (item.id === id ? { ...item, is_verified: true } : item)));
      if (onUserRefresh) onUserRefresh();
    } catch {
      setCabs((prev) => prev.map((item) => (item.id === id ? { ...item, is_verified: true } : item)));
    }
  };

  const handleRejectCab = async (id) => {
    if (!user?.token) return;
    try {
      await fetch(`${API_BASE}/cabs/${id}`, {
        method: "DELETE",
        headers: { "Authorization": `Bearer ${user.token}` }
      });
      setCabs((prev) => prev.filter((item) => item.id !== id));
    } catch {
      setCabs((prev) => prev.filter((item) => item.id !== id));
    }
  };

  const verifiedCabs = cabs.filter((c) => c.is_verified !== false);
  const pendingCabs = cabs.filter((c) => c.is_verified === false);

  return (
    <div className="autocab-wrap">
      <div className="autocab-hero autocab-hero--cab">
        <div className="autocab-hero__content">
          <h2>🚖 Campus & Local Cab Drivers</h2>
          <p>Reliable sedans, SUVs, and travellers for railway drops, airport transfers, and group journeys.</p>
        </div>
        <div className="autocab-hero__actions">
          <button
            className={`autocab-btn-tab ${activeTab === "directory" ? "is-active" : ""}`}
            onClick={() => setActiveTab("directory")}
          >
            📋 Directory ({verifiedCabs.length})
          </button>
          <button
            className={`autocab-btn-tab ${activeTab === "suggest" ? "is-active" : ""}`}
            onClick={() => {
              if (!user && onOpenAuth) {
                onOpenAuth();
                return;
              }
              setActiveTab("suggest");
            }}
          >
            ➕ Suggest Cab
          </button>
          {user && user.is_admin && (
            <button
              className={`autocab-btn-tab autocab-btn-tab--admin ${activeTab === "admin" ? "is-active" : ""}`}
              onClick={() => setActiveTab("admin")}
            >
              🛡️ Admin Queue {pendingCabs.length > 0 && <span className="admin-badge">{pendingCabs.length}</span>}
            </button>
          )}
        </div>
      </div>

      {activeTab === "directory" && (
        <ul className="autocab-list">
          {verifiedCabs.map((cab) => (
            <li key={cab.id} className="autocab-card autocab-card--cab">
              <div className="card-info">
                <div className="cab-tags">
                  <span className="vehicle-tag">🚗 {cab.vehicle_type}</span>
                  <span className="location-tag">📍 Base: {cab.base_location}</span>
                </div>
                <h4 className="driver-name">{cab.name}</h4>
                <span className="driver-phone">{cab.phone}</span>
                {cab.notes && <p className="cab-notes">✨ {cab.notes}</p>}
              </div>
              <div className="card-actions">
                <a href={`tel:${cab.phone}`} className="action-btn action-btn--round action-btn--call" aria-label="Call Now" title="Call Now">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"></path></svg>
                </a>
                {cab.has_whatsapp !== false && (
                  <div className="wa-container">
                    <a
                      href={`https://wa.me/${cab.phone.replace(/[^0-9]/g, "").length === 10 ? '91' + cab.phone.replace(/[^0-9]/g, "") : cab.phone.replace(/[^0-9]/g, "")}?text=Hi%2C%20I'm%20looking%20to%20book%20a%20cab%20from%20IIIT%20Kottayam`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="action-btn action-btn--round action-btn--wa-round"
                      aria-label="WhatsApp Book" title="WhatsApp Book"
                    >
                      <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="currentColor" stroke="none"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>
                    </a>
                    <button className="report-wa-btn" onClick={() => handleReportNoWA(cab.id)} title="Report if this number doesn't have WhatsApp">No WA?</button>
                  </div>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}

      {activeTab === "suggest" && (
        <div className="suggest-card">
          <h3>➕ Suggest a Cab / Taxi for Verification</h3>
          <p className="suggest-desc">
            Know a dependable cab driver or travel agency? Submit their details here. Our admin team will verify and add them to the campus cab list!
          </p>

          {submitStatus === "success" ? (
            <div className="suggest-success">
              <span className="success-icon">✓</span>
              <h4>Thank you!</h4>
              <p>Your cab recommendation has been submitted to the Admin Verification Queue.</p>
              <button className="reset-btn" onClick={() => setSubmitStatus("idle")}>Submit Another</button>
            </div>
          ) : (
            <form className="suggest-form" onSubmit={handleSuggest}>
              {submitError && <div className="auth-error-banner" style={{ marginBottom: "15px" }}><span>!</span> {submitError}</div>}
              <div className="form-row">
                <label>Driver / Agency Name *</label>
                <input
                  type="text"
                  placeholder="e.g. KC Travels / Renjith"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>
              <div className="form-row">
                <label>Phone Number</label>
                <input
                  type="tel"
                  placeholder="+91 98765 43210"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  required
                />
              </div>
              <div className="form-row">
                <label>Vehicle Type</label>
                <select value={vehicleType} onChange={(e) => setVehicleType(e.target.value)}>
                  <option value="Sedan / Taxi">Sedan / Taxi (4-Seater)</option>
                  <option value="SUV / Ertiga">SUV / Ertiga (6-7 Seater)</option>
                  <option value="Tempo Traveller">Tempo Traveller (12-20 Seater)</option>
                  <option value="Multi-Vehicle Fleet">Multi-Vehicle Fleet</option>
                </select>
              </div>
              <div className="form-row">
                <label>Base Location</label>
                <input
                  type="text"
                  placeholder="e.g. Pala, Ettumanoor, Kottayam"
                  value={baseLocation}
                  onChange={(e) => setBaseLocation(e.target.value)}
                  required
                />
              </div>
              <div className="form-row">
                <label>Notes & Trip Types (Optional)</label>
                <input
                  type="text"
                  placeholder="e.g. Airport drops, railway trips, available 24/7"
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                />
              </div>
              <button type="submit" className="submit-auto-btn" disabled={submitStatus === "loading"}>
                {submitStatus === "loading" ? "Submitting..." : "Send Cab for Verification 🚀"}
              </button>
            </form>
          )}
        </div>
      )}

      {activeTab === "admin" && user && user.is_admin && (
        <div className="admin-queue">
          <div className="admin-head">
            <h3>🛡️ Centralized Admin Verification Hub — Cabs</h3>
            <p>Review and approve newly submitted cab driver contacts.</p>
          </div>

          <div className="admin-section">
            <h4 className="admin-subtitle">Pending Cab Verifications ({pendingCabs.length})</h4>
            {pendingCabs.length === 0 ? (
              <p className="empty-state">No pending cab verifications in queue. All clean! ✨</p>
            ) : (
              <ul className="autocab-list">
                {pendingCabs.map((cab) => (
                  <li key={cab.id} className="autocab-card autocab-card--pending">
                    <div className="card-info">
                      <span className="pending-badge">⚠️ Pending Review</span>
                      <h4 className="driver-name">{cab.name} <span className="driver-phone">({cab.phone})</span></h4>
                      <p className="stand-info">📍 Base: <strong>{cab.base_location}</strong> · 🚗 {cab.vehicle_type}</p>
                      {cab.notes && <p className="cab-notes">✨ {cab.notes}</p>}
                      {cab.submitted_by && <p className="submitted-by">Submitted by: <strong>{cab.submitted_by}</strong></p>}
                    </div>
                    <div className="admin-actions">
                      <button onClick={() => handleVerifyCab(cab.id)} className="admin-btn admin-btn--verify">
                        ✓ Verify & Approve
                      </button>
                      <button onClick={() => handleRejectCab(cab.id)} className="admin-btn admin-btn--reject">
                        ✕ Reject / Spam
                      </button>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
