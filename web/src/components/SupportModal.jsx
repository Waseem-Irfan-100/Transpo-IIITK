import { useEffect } from "react";
import { createPortal } from "react-dom";
import SupportCarousel from "./SupportCarousel";
import { useState } from "react";
import "./Profile.css";
import { useBackClose } from "../navHistory";

const API_BASE = import.meta.env.VITE_API_BASE || "/api";
const ISSUE_CATEGORIES = ["Bug", "Wrong Schedule", "UI", "Missing Route", "Other"];

export default function SupportModal({ onClose, user }) {
  const [issueForm, setIssueForm] = useState({ category: "Bug", message: "" });
  const [issueStatus, setIssueStatus] = useState("idle");
  const [issueError, setIssueError] = useState("");
  useBackClose(true, onClose);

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
          submitted_by: user?.college_mail_id || user?.email || null,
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
        <p className="sc-sheet__sub">Swipe to meet the team. Tap a number to call or WhatsApp, or tap an email to write to them.</p>
        <SupportCarousel />
        
        <div className="profile__panel" style={{ marginTop: "20px", border: "1px solid var(--border)", borderRadius: "var(--radius-lg)", padding: "20px" }}>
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
                  style={{ background: "var(--surface-2)", color: "var(--text-primary)", border: "1px solid var(--border)", padding: "10px", borderRadius: "8px", width: "100%" }}
                >
                  {ISSUE_CATEGORIES.map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div className="profile__form-group" style={{ marginTop: "16px" }}>
                <label htmlFor="issue-message">Describe the issue</label>
                <textarea
                  id="issue-message"
                  rows={4}
                  maxLength={1000}
                  placeholder="Please describe the issue in detail..."
                  value={issueForm.message}
                  onChange={(e) => setIssueForm((f) => ({ ...f, message: e.target.value }))}
                  required
                  style={{ background: "var(--surface-2)", color: "var(--text-primary)", border: "1px solid var(--border)", padding: "10px", borderRadius: "8px", width: "100%", boxSizing: "border-box", resize: "vertical" }}
                />
                <div style={{ textAlign: "right", fontSize: "12px", color: "var(--text-secondary)", marginTop: "4px" }}>
                  {issueForm.message.length}/1000
                </div>
              </div>
              {issueError && <p className="profile__issue-error" style={{ color: "var(--error)" }}>{issueError}</p>}
              <button
                type="submit"
                className="profile__submit-btn"
                disabled={issueStatus === "loading" || !issueForm.message.trim()}
                style={{ marginTop: "16px", width: "100%", background: "var(--brand)", color: "white", border: "none", padding: "12px", borderRadius: "8px", fontWeight: "bold", cursor: "pointer" }}
              >
                {issueStatus === "loading" ? "Submitting…" : "Submit Report"}
              </button>
            </form>
          )}
        </div>
      </div>
    </div>,
    document.body
  );
}
