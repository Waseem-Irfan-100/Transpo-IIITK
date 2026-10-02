import { useState, useEffect, useCallback } from "react";
import "./Profile.css";

const API_BASE = import.meta.env.VITE_API_BASE || "/api";

const ISSUE_CATEGORIES = ["Bug", "Wrong Schedule", "UI", "Missing Route", "Other"];

const STATUS_BADGE = {
  open: { label: "Open", cls: "profile__issue-badge--open" },
  in_review: { label: "In Review", cls: "profile__issue-badge--review" },
  resolved: { label: "Resolved", cls: "profile__issue-badge--resolved" },
};



function ScoreBar({ score }) {
  const level =
    score >= 100 ? { label: "Gold Contributor", color: "#f59e0b", pct: 100 } :
    score >= 50  ? { label: "Silver Contributor", color: "#94a3b8", pct: Math.round((score / 100) * 100) } :
    score >= 20  ? { label: "Active Member", color: "#60a5fa", pct: Math.round((score / 50) * 100) } :
                   { label: "New Member", color: "#a78bfa", pct: Math.round((score / 20) * 100) };
  return (
    <div className="profile__score-bar-wrap">
      <div className="profile__score-bar-track">
        <div
          className="profile__score-bar-fill"
          style={{ width: `${Math.min(level.pct, 100)}%`, background: level.color }}
        />
      </div>
      <span className="profile__score-level" style={{ color: level.color }}>{level.label}</span>
    </div>
  );
}

export function ProfileSection({ user, onOpenAuth }) {
  const [activeTab, setActiveTab] = useState("overview"); // overview | submissions | report
  const [submissions, setSubmissions] = useState([]);
  const [loadingSubs, setLoadingSubs] = useState(false);
  const [issueForm, setIssueForm] = useState({ category: "Bug", message: "" });
  const [issueStatus, setIssueStatus] = useState("idle"); // idle | loading | success | error
  const [issueError, setIssueError] = useState("");

  const [poolHistory, setPoolHistory] = useState([]);
  const [loadingPools, setLoadingPools] = useState(false);

  // Admin Hub states
  const [pendingFeedbackGroups, setPendingFeedbackGroups] = useState([]);
  const [loadingAdmin, setLoadingAdmin] = useState(false);

  const fetchSubmissions = useCallback(async () => {
    if (!user?.token || !user?.roll_number) return;
    setLoadingSubs(true);
    try {
      const res = await fetch(`${API_BASE}/users/${user.roll_number}/submissions/`, {
        headers: { Authorization: `Bearer ${user.token}` },
        signal: AbortSignal.timeout(4000),
      });
      if (res.ok) {
        setSubmissions(await res.json());
      }
    } catch {
      // Keep empty - no fallback needed for submissions
    } finally {
      setLoadingSubs(false);
    }
  }, [user]);

  const fetchPoolHistory = useCallback(async () => {
    if (!user?.roll_number) return;
    setLoadingPools(true);
    try {
      const res = await fetch(`${API_BASE}/users/${user.roll_number}/pools/history`);
      if (res.ok) {
        setPoolHistory(await res.json());
      }
    } catch {
      // ignore
    } finally {
      setLoadingPools(false);
    }
  }, [user]);

  const fetchAdminHub = useCallback(async () => {
    if (user?.type !== "admin" || !user?.token) return;
    setLoadingAdmin(true);
    try {
      const res = await fetch(`${API_BASE}/admin/pending/`, {
        headers: { Authorization: `Bearer ${user.token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setPendingFeedbackGroups(data.feedback_groups || []);
      }
    } catch {
      // ignore
    } finally {
      setLoadingAdmin(false);
    }
  }, [user]);

  useEffect(() => {
    if (activeTab === "submissions") fetchSubmissions();
    if (activeTab === "pools") fetchPoolHistory();
    if (activeTab === "adminhub") fetchAdminHub();
  }, [activeTab, fetchSubmissions, fetchPoolHistory, fetchAdminHub]);

  const handleVerifyFeedback = async (id) => {
    if (!user?.token) return;
    try {
      await fetch(`${API_BASE}/feedback/${id}/verify/`, {
        method: "PUT",
        headers: { "Authorization": `Bearer ${user.token}` }
      });
    } catch { }
  };

  const handleRejectFeedback = async (id) => {
    if (!user?.token) return;
    try {
      await fetch(`${API_BASE}/feedback/${id}/reject/`, {
        method: "PUT",
        headers: { "Authorization": `Bearer ${user.token}` }
      });
    } catch { }
  };

  const handleIssueSubmit = async (e) => {
    e.preventDefault();
    if (!issueForm.message.trim()) return;
    setIssueStatus("loading");
    setIssueError("");
    try {
      const res = await fetch(`${API_BASE}/issues/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          category: issueForm.category,
          message: issueForm.message.trim(),
          submitted_by: user?.roll_number || null,
        }),
      });
      if (res.ok) {
        setIssueStatus("success");
        setIssueForm({ category: "Bug", message: "" });
        setTimeout(() => setIssueStatus("idle"), 4000);
      } else {
        throw new Error();
      }
    } catch {
      setIssueStatus("error");
      setIssueError("Failed to submit. Please try again.");
    }
  };

  // ── Guest view ──────────────────────────────────────────────────────────────
  if (!user) {
    return (
      <div className="profile__guest-wrap">
        <div className="profile__guest-card">
          <div className="profile__guest-icon">👤</div>
          <h2 className="profile__guest-title">Your Profile</h2>
          <p className="profile__guest-sub">
            Log in with your IIIT Kottayam account to view your profile, track your
            bus schedule corrections, and report issues to the Transpo team.
          </p>
          <button className="profile__guest-cta" onClick={onOpenAuth}>
            Login / Sign Up
          </button>
          <div className="profile__guest-features">
            <div className="profile__guest-feat">⭐ Track your reliability votes</div>
            <div className="profile__guest-feat">📋 See your submitted corrections</div>
            <div className="profile__guest-feat">🏆 Earn community score points</div>
            <div className="profile__guest-feat">🐛 Report bugs & schedule issues</div>
          </div>
        </div>
      </div>
    );
  }

  // ── Logged-in view ──────────────────────────────────────────────────────────
  const initials = (user.full_name || "?")
    .split(" ")
    .slice(0, 2)
    .map((w) => w[0]?.toUpperCase() || "")
    .join("");

  const userTypeLabel = {
    student: "Student",
    staff: "Faculty / Staff",
    guest: "Guest",
    admin: "Admin",
  }[user.user_type] || user.user_type;

  return (
    <div className="profile__wrap">
      {/* ── Profile card ── */}
      <div className="profile__card">
        <div className="profile__avatar">{initials}</div>
        <div className="profile__info">
          <h2 className="profile__name">{user.full_name}</h2>
          <span className="profile__roll">{user.roll_number}</span>
          {user.college_mail_id && (
            <span className="profile__mail">{user.college_mail_id}</span>
          )}
          <div className="profile__meta-row">
            <span className="profile__badge profile__badge--type">{userTypeLabel}</span>
            {user.is_admin && (
              <span className="profile__badge profile__badge--admin">Admin</span>
            )}
          </div>
        </div>
        <div className="profile__score-box">
          <span className="profile__score-num">{user.score ?? 0}</span>
          <span className="profile__score-label">Points</span>
          <span style={{ marginTop: "6px", fontSize: "11px", fontWeight: "800", padding: "3px 10px", borderRadius: "12px", background: `var(--surface-2)`, color: "var(--text-secondary)", border: "1px solid var(--border)" }}>
            {user.score >= 100 ? "Gold Contributor" : user.score >= 50 ? "Silver Contributor" : user.score >= 20 ? "Active Member" : "New Member"}
          </span>
        </div>
      </div>



      {/* ── Sub-tabs ── */}
      <div className="profile__tabs" role="tablist">
        {[
          { id: "overview", label: "Overview", icon: <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg> },
          { id: "submissions", label: "My Submissions", icon: <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><rect width="8" height="4" x="8" y="2" rx="1" ry="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M12 11h4"/><path d="M12 16h4"/><path d="M8 11h.01"/><path d="M8 16h.01"/></svg> },
          { id: "pools", label: "Pool History", icon: <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/></svg> },
          { id: "report", label: "Report Issue", icon: <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d="m8 2 1.88 1.88"/><path d="M14.12 3.88 16 2"/><path d="M9 7.13v-1a3.003 3.003 0 1 1 6 0v1"/><path d="M12 20c-3.3 0-6-2.7-6-6v-3a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v3c0 3.3-2.7 6-6 6"/><path d="M12 20v-9"/><path d="M6.53 9C4.6 8.8 3 7.1 3 5"/><path d="M6 13H2"/><path d="M3 21c0-2.1 1.7-3.9 3.8-4"/><path d="M20.97 5c0 1.8-1.6 3.5-3.5 3.7"/><path d="M22 13h-4"/><path d="M17.2 17c2.1.1 3.8 1.9 3.8 4"/></svg> },
          ...(user?.type === "admin" ? [{ id: "adminhub", label: "Admin Hub", icon: <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d="m12 3-1.9 5.8a2 2 0 0 1-1.287 1.288L3 12l5.8 1.9a2 2 0 0 1 1.288 1.287L12 21l1.9-5.8a2 2 0 0 1 1.287-1.288L21 12l-5.8-1.9a2 2 0 0 1-1.288-1.287Z"/></svg> }] : [])
        ].map((t) => (
          <button
            key={t.id}
            role="tab"
            aria-selected={activeTab === t.id}
            className={`profile__tab ${activeTab === t.id ? "profile__tab--active" : ""}`}
            onClick={() => setActiveTab(t.id)}
          >
            <span>{t.icon}</span> {t.label}
          </button>
        ))}
      </div>

      {/* ── Overview tab ── */}
      {activeTab === "overview" && (
        <div className="profile__panel">
          <h3 className="profile__panel-title">How Community Points Work</h3>
          <div className="profile__points-grid">
            <div className="profile__points-item">
              <span className="profile__points-icon">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/><path d="m15 5 4 4"/></svg>
              </span>
              <div>
                <strong>Submit a correction</strong>
                <p>Report a wrong bus timing or schedule</p>
              </div>
              <span className="profile__points-val">-</span>
            </div>
            <div className="profile__points-item">
              <span className="profile__points-icon" style={{ color: "#10b981" }}>
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
              </span>
              <div>
                <strong>Correction verified</strong>
                <p>Admin confirms your correction is accurate</p>
              </div>
              <span className="profile__points-val profile__points-val--pos">+10 pts</span>
            </div>
            <div className="profile__points-item">
              <span className="profile__points-icon">
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M4 6 2 7"/><path d="M10 6h4"/><path d="m22 7-2-1"/><rect width="16" height="16" x="4" y="3" rx="2"/><path d="M4 11h16"/><path d="M8 15h.01"/><path d="M16 15h.01"/><path d="M6 19v2"/><path d="M18 19v2"/></svg>
              </span>
              <div>
                <strong>Bus reliability star</strong>
                <p>Vote that a bus is running on time today</p>
              </div>
              <span className="profile__points-val">Community</span>
            </div>
            <div className="profile__points-item">
              <span className="profile__points-icon" style={{ color: "#f59e0b" }}>
                <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg>
              </span>
              <div>
                <strong>Auto/Cab suggestion</strong>
                <p>Suggest a new driver (verified by admin)</p>
              </div>
              <span className="profile__points-val profile__points-val--pos">+10 pts</span>
            </div>
          </div>

          <h3 className="profile__panel-title" style={{ marginTop: 20 }}>Levels</h3>
          <div className="profile__levels">
            {[
              { label: "New Member", range: "0-19 pts", color: "#a78bfa" },
              { label: "Active Member", range: "20-49 pts", color: "#60a5fa" },
              { label: "Silver Contributor", range: "50-99 pts", color: "#94a3b8" },
              { label: "Gold Contributor", range: "100+ pts", color: "#f59e0b" },
            ].map((lv) => (
              <div key={lv.label} className="profile__level-item">
                <span className="profile__level-dot" style={{ background: lv.color }} />
                <strong>{lv.label}</strong>
                <span className="profile__level-range">{lv.range}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ── Pools tab ── */}
      {activeTab === "pools" && (
        <div className="profile__panel">
          <h3 className="profile__panel-title">My Pool History</h3>
          {loadingPools ? (
            <div className="profile__loading">Loading your past pools…</div>
          ) : poolHistory.length === 0 ? (
            <div className="profile__empty">No past pool requests found.</div>
          ) : (
            <div className="profile__subs-list">
              {poolHistory.map((pool) => (
                <div key={pool.id} className="profile__sub-card">
                  <div className="profile__sub-header">
                    <span className="profile__sub-stop">{pool.origin} → {pool.destination}</span>
                    <span className="profile__sub-date">{new Date(pool.created_at).toLocaleDateString()}</span>
                  </div>
                  <div className="profile__sub-body" style={{ marginTop: 8 }}>
                    <p style={{ fontSize: 13, color: "var(--text-secondary)", marginBottom: 4 }}>
                      <strong>Vehicle:</strong> {pool.vehicle_type} • <strong>Date:</strong> {pool.departure_date} at {pool.departure_time}
                    </p>
                    <p style={{ fontSize: 13, color: "var(--text-secondary)" }}>
                      <strong>Role:</strong> {pool.creator === user.roll_number.toLowerCase() ? "Creator" : "Participant"}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* ── Submissions tab ── */}
      {activeTab === "submissions" && (
        <div className="profile__panel">
          <h3 className="profile__panel-title">My Schedule Corrections</h3>
          {loadingSubs ? (
            <div className="profile__loading">Loading your submissions…</div>
          ) : submissions.length === 0 ? (
            <div className="profile__empty">
              <span>📭</span>
              <p>You haven't submitted any corrections yet.</p>
              <p className="profile__empty-hint">
                When you spot a wrong bus timing, tap <strong>"Report Correction"</strong> on any bus card.
              </p>
            </div>
          ) : (
            <div className="profile__submissions-list">
              {submissions.map((sub) => (
                <div key={sub.id} className={`profile__sub-card ${sub.is_verified ? "profile__sub-card--verified" : ""}`}>
                  <div className="profile__sub-top">
                    <span className="profile__sub-route">
                      {sub.stop_from} · {sub.bus_time}
                      {sub.operator ? ` · ${sub.operator}` : ""}
                    </span>
                    <span className={`profile__sub-badge ${sub.is_verified ? "profile__sub-badge--ok" : "profile__sub-badge--pending"}`}>
                      {sub.is_verified ? "✅ Verified" : "⏳ Pending"}
                    </span>
                  </div>
                  <p className="profile__sub-comment">{sub.comment}</p>
                  <span className="profile__sub-date">
                    {new Date(sub.submitted_at).toLocaleDateString("en-IN", {
                      day: "numeric", month: "short", year: "numeric",
                    })}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
      {/* ── Removed Pools Tab ── */}

      {/* ── Report Issue tab ── */}
      {activeTab === "report" && (
        <div className="profile__panel">
          <h3 className="profile__panel-title">Report an Issue</h3>
          <p className="profile__report-sub">
            Found a bug, wrong schedule, or have a suggestion? Let the Transpo team know.
          </p>
          {issueStatus === "success" ? (
            <div className="profile__issue-success">
              <span>✅</span>
              <strong>Issue reported successfully!</strong>
              <p>The Transpo team will review it. Thank you for helping improve the app.</p>
            </div>
          ) : (
            <form className="profile__report-form" onSubmit={handleIssueSubmit}>
              <div className="profile__form-group">
                <label htmlFor="issue-category">Category</label>
                <select
                  id="issue-category"
                  value={issueForm.category}
                  onChange={(e) => setIssueForm((f) => ({ ...f, category: e.target.value }))}
                >
                  {ISSUE_CATEGORIES.map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div className="profile__form-group">
                <label htmlFor="issue-message">Describe the issue</label>
                <textarea
                  id="issue-message"
                  rows={5}
                  maxLength={1000}
                  placeholder="Please describe the issue in detail. Include the bus route, time, or screen name if relevant…"
                  value={issueForm.message}
                  onChange={(e) => setIssueForm((f) => ({ ...f, message: e.target.value }))}
                  required
                />
                <span className="profile__char-count">{issueForm.message.length}/1000</span>
              </div>
              {issueError && <p className="profile__issue-error">{issueError}</p>}
              <button
                type="submit"
                className="profile__submit-btn"
                disabled={issueStatus === "loading" || !issueForm.message.trim()}
              >
                {issueStatus === "loading" ? "Submitting…" : "Submit Report"}
              </button>
            </form>
          )}
        </div>
      )}

      {/* ── Admin Hub tab ── */}
      {activeTab === "adminhub" && user?.type === "admin" && (
        <div className="profile__panel">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1.5rem" }}>
            <div>
              <h3 className="profile__panel-title" style={{ marginBottom: "0.25rem" }}>🛡️ Centralized Admin Hub</h3>
              <p style={{ color: "var(--text-secondary)", margin: 0 }}>
                Review and approve bus timing corrections submitted by contributors.
              </p>
            </div>
            <button 
              onClick={() => window.open(`${API_BASE}/admin/export-feedback?roll=${user.roll_number}`, "_blank")}
              style={{ background: "#3b82f6", color: "white", padding: "8px 16px", borderRadius: "8px", border: "none", cursor: "pointer", fontWeight: "600", fontSize: "14px", display: "flex", alignItems: "center", gap: "8px" }}
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/></svg>
              Export CSV
            </button>
          </div>

          {loadingAdmin ? (
            <div className="profile__empty" style={{ margin: "20px 0" }}>Loading queue...</div>
          ) : pendingFeedbackGroups.length === 0 ? (
            <div className="profile__empty" style={{ margin: "20px 0" }}>No pending corrections in the queue.</div>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
              <h4 style={{ margin: "0", color: "var(--text-primary)" }}>🚌 Pending Timing Corrections ({pendingFeedbackGroups.reduce((acc, g) => acc + g.requests.length, 0)})</h4>
              <ul className="profile__sub-list" style={{ listStyle: "none", padding: 0, margin: 0, display: "flex", flexDirection: "column", gap: "16px" }}>
                {pendingFeedbackGroups.map((group) => (
                  <li key={group.bus_key} className="profile__sub-card" style={{ flexDirection: "column", alignItems: "stretch", gap: "12px", border: "1px solid var(--border)", background: "var(--surface-1)" }}>
                    <div style={{ borderBottom: "1px solid var(--border)", paddingBottom: "12px" }}>
                      <span className="profile__issue-badge profile__issue-badge--review">⏱️ {group.stop_from} · {group.bus_time} ({group.operator || "Bus"})</span>
                    </div>
                    <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
                      {group.requests.map(fb => (
                        <div key={fb.id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", background: "var(--bg-main)", padding: "12px", borderRadius: "8px", border: "1px solid var(--border)" }}>
                          <div>
                            <p style={{ fontSize: "14px", margin: "0 0 6px", color: "var(--text-primary)", fontWeight: "500" }}>
                              &ldquo;{fb.comment}&rdquo;
                            </p>
                            <span style={{ fontSize: "12px", color: "var(--text-secondary)" }}>
                              👤 Contributed by: <strong>{fb.submitted_by || "Anonymous"}</strong>
                            </span>
                          </div>
                          <div style={{ display: "flex", gap: "8px" }}>
                            <button onClick={() => {
                              handleVerifyFeedback(fb.id);
                              setPendingFeedbackGroups(prev => prev.map(g => g.bus_key === group.bus_key ? { ...g, requests: g.requests.filter(r => r.id !== fb.id) } : g).filter(g => g.requests.length > 0));
                            }} style={{ background: "#10b981", color: "white", padding: "6px 12px", borderRadius: "6px", border: "none", cursor: "pointer", fontWeight: "600", fontSize: "13px" }}>
                              ✓ Approve
                            </button>
                            <button onClick={() => {
                              handleRejectFeedback(fb.id);
                              setPendingFeedbackGroups(prev => prev.map(g => g.bus_key === group.bus_key ? { ...g, requests: g.requests.filter(r => r.id !== fb.id) } : g).filter(g => g.requests.length > 0));
                            }} style={{ background: "#ef4444", color: "white", padding: "6px 12px", borderRadius: "6px", border: "none", cursor: "pointer", fontWeight: "600", fontSize: "13px" }}>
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
        </div>
      )}
    </div>
  );
}
