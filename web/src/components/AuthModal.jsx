import { useState } from "react";
import "./AuthModal.css";
import TermsModal from "./TermsModal";

const API_BASE = import.meta.env.VITE_API_BASE || "/api";

export default function AuthModal({ isOpen, onClose, onAuthSuccess }) {
  const [tab, setTab] = useState("login"); // "login" or "signup"
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");

  // Login form state
  const [loginRoll, setLoginRoll] = useState("");
  const [loginPass, setLoginPass] = useState("");
  const [showPassword, setShowPassword] = useState(false);

  // Signup form state
  const [userType, setUserType] = useState("student"); // "student", "staff", "guest"
  const [fullName, setFullName] = useState("");
  const [signupRoll, setSignupRoll] = useState("");
  const [phone, setPhone] = useState("");
  const [mail, setMail] = useState("");
  const [signupPass, setSignupPass] = useState("");
  const [confirmPass, setConfirmPass] = useState("");

  // Phone/Email OTP Verification state
  const [otpStep, setOtpStep] = useState(false);
  const [enteredOtp, setEnteredOtp] = useState("");
  const [generatedOtp, setGeneratedOtp] = useState("");
  const [smtpStatus, setSmtpStatus] = useState(null);

  // Forgot password flow state
  const [forgotMail, setForgotMail] = useState("");
  const [forgotPass, setForgotPass] = useState("");
  const [confirmForgotPass, setConfirmForgotPass] = useState("");

  // Terms & Conditions state
  const [termsAccepted, setTermsAccepted] = useState(false);
  const [showTerms, setShowTerms] = useState(false);

  if (!isOpen) return null;

  const handleCloseModal = () => {
    setOtpStep(false);
    setErrorMsg("");
    setSmtpStatus(null);
    onClose();
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setErrorMsg("");
    if (!loginRoll.trim() || !loginPass) {
      setErrorMsg("Please enter both roll number and password.");
      return;
    }
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/auth/login/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          roll_number: loginRoll.trim(),
          password: loginPass,
        }),
      });
      if (res.ok) {
        const user = await res.json();
        localStorage.setItem("transpo_user", JSON.stringify(user));
        onAuthSuccess(user);
        handleCloseModal();
      } else {
        const err = await res.json();
        setErrorMsg(err.detail || "Invalid credentials. Please verify your username or password.");
      }
    } catch (err) {
      setErrorMsg("Unable to connect to server. Please check your connection and try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleSignup = async (e) => {
    e.preventDefault();
    setErrorMsg("");
    setSmtpStatus({ type: "info", text: "Connecting to campus SMTP server..." });
    if (signupPass !== confirmPass) {
      setErrorMsg("Entered passwords do not match.");
      return;
    }
    if (userType === "student" && !signupRoll.trim()) {
      setErrorMsg("Please enter your roll number.");
      return;
    }
    if (!fullName.trim() || !mail.trim()) {
      setErrorMsg("Please complete all required details.");
      return;
    }
    if (!mail.includes("@") || !mail.includes(".")) {
      setErrorMsg("Please enter a valid email address.");
      return;
    }
    if (userType !== "guest" && !mail.toLowerCase().endsWith("@iiitkottayam.ac.in")) {
      setErrorMsg("Students and Staff must use a @iiitkottayam.ac.in email address.");
      return;
    }
    // Trigger physical SMTP delivery over backend API — OTP is generated server-side
    try {
      const res = await fetch(`${API_BASE}/auth/send-otp/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          college_mail_id: mail.trim(),
          name: fullName.trim(),
          intent: "signup"
        })
      });
      if (res.ok) {
        setEnteredOtp("");
        setOtpStep(true);
        const data = await res.json();
        if (data.status === "success") {
          setSmtpStatus({ type: "success", text: `✓ OTP verification email delivered to ${mail.trim()}. Please check your inbox.` });
        } else if (data.status === "unconfigured") {
          setSmtpStatus({ type: "warning", text: `⚠️ SMTP not configured on server. Contact the admin.` });
        } else {
          setSmtpStatus({ type: "error", text: `⚠️ SMTP error: ${data.message}` });
        }
      } else {
        const err = await res.json().catch(() => ({}));
        setErrorMsg(err.detail || "Failed to send OTP. Please check your email and try again.");
        setSmtpStatus(null);
      }
    } catch (err) {
      setOtpStep(false);
      setSmtpStatus(null);
      setErrorMsg("Unable to connect to server. Please ensure the backend is running.");
    }
  };

  const handleVerifyOtp = async (e) => {
    e.preventDefault();
    setErrorMsg("");
    if (enteredOtp.length !== 6) {
      setErrorMsg("Please enter the 6-digit OTP sent to your college email address.");
      return;
    }
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/auth/signup/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          full_name: fullName.trim(),
          roll_number: userType === "student" ? signupRoll.trim() : null,
          user_type: userType,
          phone_number: phone.trim() || "N/A",
          college_mail_id: mail.trim(),
          password: signupPass,
          confirm_password: confirmPass,
          otp_code: enteredOtp,  // Server verifies this
        }),
      });
      if (res.ok) {
        const user = await res.json();
        localStorage.setItem("transpo_user", JSON.stringify(user));
        onAuthSuccess(user);
        handleCloseModal();
      } else {
        const err = await res.json();
        setErrorMsg(err.detail || "Registration failed. Roll number might already be active.");
      }
    } catch (err) {
      setErrorMsg("Unable to connect to server. Please check your connection and try again.");
    } finally {
      setLoading(false);
      setOtpStep(false);
    }
  };

  const handleForgotRequestOtp = async (e) => {
    e.preventDefault();
    setErrorMsg("");
    setSmtpStatus({ type: "info", text: "Connecting to campus SMTP server..." });

    if (!forgotMail.includes("@") || !forgotMail.includes(".")) {
      setErrorMsg("Please enter a valid college email address.");
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/auth/send-otp/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          college_mail_id: forgotMail.trim(),
          name: "User",
          intent: "reset"
        })
      });
      if (res.ok) {
        setEnteredOtp("");
        setOtpStep(true);
        const data = await res.json();
        if (data.status === "success") {
          setSmtpStatus({ type: "success", text: `✓ Password reset OTP sent to ${forgotMail.trim()}!` });
        } else if (data.status === "unconfigured") {
          setSmtpStatus({ type: "warning", text: `⚠️ Real SMTP unconfigured: Check backend/app/main.py.` });
        } else {
          setSmtpStatus({ type: "error", text: `⚠️ SMTP delivery attempted: ${data.message}` });
        }
      } else {
        const err = await res.json().catch(() => ({}));
        setErrorMsg(err.detail || "Email is not registered.");
        setSmtpStatus(null);
      }
    } catch (err) {
      setSmtpStatus({ type: "warning", text: "⚠️ Offline evaluation mode: Ensure FastAPI backend server is running." });
    }
  };

  const handleForgotResetPassword = async (e) => {
    e.preventDefault();
    setErrorMsg("");
    
    if (enteredOtp.length !== 6) {
      setErrorMsg("Please enter the 6-digit OTP sent to your email.");
      return;
    }
    if (forgotPass !== confirmForgotPass) {
      setErrorMsg("Entered passwords do not match.");
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/auth/reset-password/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          college_mail_id: forgotMail.trim(),
          otp_code: enteredOtp,
          new_password: forgotPass,
        }),
      });
      if (res.ok) {
        setOtpStep(false);
        setTab("login");
        setForgotMail("");
        setForgotPass("");
        setConfirmForgotPass("");
        setErrorMsg("Password successfully reset! You can now log in.");
      } else {
        const err = await res.json();
        setErrorMsg(err.detail || "Failed to reset password.");
      }
    } catch (err) {
      setErrorMsg("Network error. Please try again later.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-modal-overlay" onClick={handleCloseModal}>
      <div className="auth-modal-content" onClick={(e) => e.stopPropagation()}>
        <button className="auth-modal-close" onClick={handleCloseModal} aria-label="Close modal">
          ✕
        </button>

        {otpStep ? (
          <div className="auth-otp-container">
            <h4 className="auth-otp-title">Verify College Email Address</h4>
            <p className="auth-otp-subtitle">
              An email confirmation OTP has been dispatched to <strong>{mail}</strong>.
            </p>

            {smtpStatus && (
              <div style={{
                padding: "10px 12px",
                margin: "10px 0",
                borderRadius: "8px",
                fontSize: "12px",
                lineHeight: "1.4",
                fontWeight: "500",
                textAlign: "left",
                border: "1px solid",
                background: smtpStatus.type === "success" ? "#f0fdf4" : smtpStatus.type === "error" ? "#fef2f2" : "#fffbeb",
                borderColor: smtpStatus.type === "success" ? "#bbf7d0" : smtpStatus.type === "error" ? "#fecaca" : "#fde68a",
                color: smtpStatus.type === "success" ? "#166534" : smtpStatus.type === "error" ? "#991b1b" : "#92400e"
              }}>
                {smtpStatus.text}
              </div>
            )}


            <form onSubmit={tab === "forgot" ? handleForgotResetPassword : handleVerifyOtp} className="auth-otp-form">
              <div className="auth-otp-input-wrapper">
                <label>Enter 6-Digit Security Code</label>
                <input
                  type="text"
                  maxLength={6}
                  placeholder="• • • • • •"
                  value={enteredOtp}
                  onChange={(e) => {
                    const val = e.target.value.replace(/[^0-9]/g, "");
                    setEnteredOtp(val);
                    setErrorMsg("");
                  }}
                  autoFocus
                  className="auth-otp-input"
                  required
                />
              </div>

              {tab === "forgot" && (
                <div className="auth-row" style={{ marginTop: "16px" }}>
                  <div className="auth-field" style={{ flex: 1, marginBottom: 0, position: "relative" }}>
                    <label>New Password</label>
                    <input
                      type={showPassword ? "text" : "password"}
                      placeholder="At least 8 characters"
                      value={forgotPass}
                      onChange={(e) => setForgotPass(e.target.value)}
                      required
                    />
                    <button type="button" onClick={() => setShowPassword(!showPassword)} style={{ position: "absolute", right: "12px", top: "36px", background: "none", border: "none", cursor: "pointer", color: "#64748b" }}>
                      {showPassword ? (
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" style={{ width: "20px", height: "20px" }}><path strokeLinecap="round" strokeLinejoin="round" d="M3.98 8.223A10.477 10.477 0 0 0 1.934 12C3.226 16.338 7.244 19.5 12 19.5c.993 0 1.953-.138 2.863-.395M6.228 6.228A10.451 10.451 0 0 1 12 4.5c4.756 0 8.773 3.162 10.065 7.498a10.522 10.522 0 0 1-4.293 5.774M6.228 6.228 3 3m3.228 3.228 3.65 3.65m7.894 7.894L21 21m-3.228-3.228-3.65-3.65m0 0a3 3 0 1 0-4.243-4.243m4.242 4.242L9.88 9.88" /></svg>
                      ) : (
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" style={{ width: "20px", height: "20px" }}><path strokeLinecap="round" strokeLinejoin="round" d="M2.036 12.322a1.012 1.012 0 0 1 0-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178Z" /><path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" /></svg>
                      )}
                    </button>
                  </div>
                  <div className="auth-field" style={{ flex: 1, marginBottom: 0, position: "relative" }}>
                    <label>Confirm Password</label>
                    <input
                      type={showPassword ? "text" : "password"}
                      placeholder="Repeat new password"
                      value={confirmForgotPass}
                      onChange={(e) => setConfirmForgotPass(e.target.value)}
                      required
                      style={{
                        borderColor: confirmForgotPass && confirmForgotPass !== forgotPass ? "#ef4444" : undefined
                      }}
                    />
                    <button type="button" onClick={() => setShowPassword(!showPassword)} style={{ position: "absolute", right: "12px", top: "36px", background: "none", border: "none", cursor: "pointer", color: "#64748b" }}>
                      {showPassword ? (
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" style={{ width: "20px", height: "20px" }}><path strokeLinecap="round" strokeLinejoin="round" d="M3.98 8.223A10.477 10.477 0 0 0 1.934 12C3.226 16.338 7.244 19.5 12 19.5c.993 0 1.953-.138 2.863-.395M6.228 6.228A10.451 10.451 0 0 1 12 4.5c4.756 0 8.773 3.162 10.065 7.498a10.522 10.522 0 0 1-4.293 5.774M6.228 6.228 3 3m3.228 3.228 3.65 3.65m7.894 7.894L21 21m-3.228-3.228-3.65-3.65m0 0a3 3 0 1 0-4.243-4.243m4.242 4.242L9.88 9.88" /></svg>
                      ) : (
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" style={{ width: "20px", height: "20px" }}><path strokeLinecap="round" strokeLinejoin="round" d="M2.036 12.322a1.012 1.012 0 0 1 0-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178Z" /><path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" /></svg>
                      )}
                    </button>
                  </div>
                </div>
              )}

              {errorMsg && <div className="auth-error-banner"><span>!</span> {errorMsg}</div>}

              <div className="auth-otp-actions">
                <button
                  type="submit"
                  className="auth-submit-btn signup-btn otp-confirm-btn"
                disabled={loading || enteredOtp.length !== 6}
                >
                  {tab === "forgot" ? (loading ? "Resetting Password..." : "Verify OTP & Reset Password") : (loading ? "Verifying & Registering..." : "Verify OTP & Create Account")}
                </button>
              </div>
            </form>

            <div className="auth-otp-footer-links">
              <button
                type="button"
                className="auth-link-btn"
                onClick={async () => {
                  const nextOtp = Math.floor(1000 + Math.random() * 9000).toString();
                  setGeneratedOtp(nextOtp);
                  setEnteredOtp("");
                  setErrorMsg("");
                  setSmtpStatus({ type: "info", text: "Resending OTP via SMTP..." });
                  try {
                    const res = await fetch(`${API_BASE}/auth/send-otp/`, {
                      method: "POST",
                      headers: { "Content-Type": "application/json" },
                      body: JSON.stringify({ college_mail_id: tab === "forgot" ? forgotMail.trim() : mail.trim(), name: tab === "forgot" ? "User" : fullName.trim() })
                    });
                    const data = await res.json();
                    if (data.status === "success") {
                      setSmtpStatus({ type: "success", text: `✓ Verification email resent to ${tab === "forgot" ? forgotMail.trim() : mail.trim()}! Please check your inbox.` });
                    } else if (data.status === "unconfigured") {
                      setSmtpStatus({ type: "warning", text: `⚠️ Real SMTP unconfigured: Open backend/app/main.py and paste your App Password into SMTP_SENDER_PASSWORD to transmit real emails.` });
                    }
                  } catch {
                    setSmtpStatus({ type: "warning", text: `⚠️ Backend SMTP unreachable. Please check your inbox once the server is back online.` });
                  }
                }}
              >
                🔄 Resend Verification Email
              </button>
              <button
                type="button"
                className="auth-link-btn back-btn"
                onClick={() => {
                  setOtpStep(false);
                  setErrorMsg("");
                }}
              >
                ✏️ Edit Email & Student Details
              </button>
            </div>
          </div>
        ) : (
          <>
            <div className="auth-modal-header">
              <img src="/transpo-logo.png" alt="Transpo Emblem" className="auth-modal-logo" />
              <h3>IIIT Kottayam Transit Portal</h3>
              <p>Access campus transit timings, verify community corrections, and manage cab contributor credentials.</p>
            </div>

            <div className="auth-tabs">
              <button
                className={`auth-tab ${tab === "login" ? "active" : ""}`}
                onClick={() => {
                  setTab("login");
                  setErrorMsg("");
                }}
              >
                Sign In
              </button>
              <button
                className={`auth-tab ${tab === "signup" ? "active" : ""}`}
                onClick={() => {
                  setTab("signup");
                  setErrorMsg("");
                }}
              >
                Create Account
              </button>
            </div>

            {errorMsg && <div className="auth-error-banner"><span>!</span> {errorMsg}</div>}

            {tab === "login" ? (
              <form className="auth-form" onSubmit={handleLogin}>
                <div className="auth-field">
                  <label>Roll Number / Username</label>
                  <input
                    type="text"
                    placeholder="20xxBxx0xxx or admin"
                    value={loginRoll}
                    onChange={(e) => setLoginRoll(e.target.value)}
                    autoFocus
                    required
                  />
                </div>

                <div className="auth-field" style={{ position: "relative" }}>
                  <label>Password</label>
                  <input
                    type={showPassword ? "text" : "password"}
                    placeholder="••••••••••••"
                    value={loginPass}
                    onChange={(e) => setLoginPass(e.target.value)}
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    style={{ position: "absolute", right: "12px", top: "36px", background: "none", border: "none", cursor: "pointer", color: "#64748b" }}
                  >
                    {showPassword ? (
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" style={{ width: "20px", height: "20px" }}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M3.98 8.223A10.477 10.477 0 0 0 1.934 12C3.226 16.338 7.244 19.5 12 19.5c.993 0 1.953-.138 2.863-.395M6.228 6.228A10.451 10.451 0 0 1 12 4.5c4.756 0 8.773 3.162 10.065 7.498a10.522 10.522 0 0 1-4.293 5.774M6.228 6.228 3 3m3.228 3.228 3.65 3.65m7.894 7.894L21 21m-3.228-3.228-3.65-3.65m0 0a3 3 0 1 0-4.243-4.243m4.242 4.242L9.88 9.88" />
                      </svg>
                    ) : (
                      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" style={{ width: "20px", height: "20px" }}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M2.036 12.322a1.012 1.012 0 0 1 0-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178Z" />
                        <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" />
                      </svg>
                    )}
                  </button>
                </div>

                <div className="auth-hint" style={{ display: "flex", justifyContent: "flex-end", alignItems: "center" }}>
                  <button
                    type="button"
                    className="auth-terms-link"
                    onClick={() => {
                      setTab("forgot");
                      setErrorMsg("");
                    }}
                  >
                    Forgot Password?
                  </button>
                </div>

                <button type="submit" className="auth-submit-btn" disabled={loading}>
                  {loading ? "Authenticating..." : "Sign In to Portal"}
                </button>
              </form>
            ) : tab === "signup" ? (
              <form className="auth-form" onSubmit={handleSignup}>
                
                <div className="auth-user-type-selector" style={{ display: "flex", gap: "8px", marginBottom: "20px", background: "#f1f5f9", padding: "4px", borderRadius: "8px" }}>
                  {["student", "staff", "guest"].map(type => (
                    <button
                      key={type}
                      type="button"
                      onClick={() => { setUserType(type); setErrorMsg(""); }}
                      style={{ 
                        flex: 1, 
                        padding: "8px 0", 
                        border: "none", 
                        background: userType === type ? "#ffffff" : "transparent",
                        color: userType === type ? "#b0412e" : "#64748b",
                        fontWeight: userType === type ? 700 : 500,
                        borderRadius: "6px",
                        boxShadow: userType === type ? "0 1px 3px rgba(0,0,0,0.1)" : "none",
                        cursor: "pointer",
                        textTransform: "capitalize",
                        transition: "all 0.2s"
                      }}
                    >
                      {type}
                    </button>
                  ))}
                </div>

                <div className="auth-row">
                  <div className="auth-field" style={userType !== 'student' ? { gridColumn: "1 / -1" } : {}}>
                    <label>Full Name</label>
                    <input
                      type="text"
                      placeholder="Username"
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      autoFocus
                      required
                    />
                  </div>
                  {userType === "student" && (
                    <div className="auth-field">
                      <label>Roll Number / ID</label>
                      <input
                        type="text"
                        placeholder="20xxBxx0xxx"
                        value={signupRoll}
                        onChange={(e) => setSignupRoll(e.target.value.toUpperCase())}
                        required
                      />
                    </div>
                  )}
                </div>

                <div className="auth-row">
                  <div className="auth-field">
                    <label>Phone Number (Optional)</label>
                    <input
                      type="tel"
                      placeholder="e.g. 9876543210"
                      value={phone}
                      onChange={(e) => setPhone(e.target.value)}
                    />
                  </div>
                  <div className="auth-field">
                    <label>{userType === "guest" ? "Email Address (Required for OTP)" : "College Email (Required for OTP)"}</label>
                    <input
                      type="email"
                      placeholder={userType === "guest" ? "name@example.com" : "name@iiitkottayam.ac.in"}
                      value={mail}
                      onChange={(e) => setMail(e.target.value.toLowerCase())}
                      required
                    />
                  </div>
                </div>

                <div className="auth-row">
                  <div className="auth-field" style={{ position: "relative" }}>
                    <label>Create Password</label>
                    <input
                      type={showPassword ? "text" : "password"}
                      placeholder="At least 8 characters"
                      value={signupPass}
                      onChange={(e) => setSignupPass(e.target.value)}
                      required
                    />
                    <button type="button" onClick={() => setShowPassword(!showPassword)} style={{ position: "absolute", right: "12px", top: "36px", background: "none", border: "none", cursor: "pointer", color: "#64748b" }}>
                      {showPassword ? (
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" style={{ width: "20px", height: "20px" }}><path strokeLinecap="round" strokeLinejoin="round" d="M3.98 8.223A10.477 10.477 0 0 0 1.934 12C3.226 16.338 7.244 19.5 12 19.5c.993 0 1.953-.138 2.863-.395M6.228 6.228A10.451 10.451 0 0 1 12 4.5c4.756 0 8.773 3.162 10.065 7.498a10.522 10.522 0 0 1-4.293 5.774M6.228 6.228 3 3m3.228 3.228 3.65 3.65m7.894 7.894L21 21m-3.228-3.228-3.65-3.65m0 0a3 3 0 1 0-4.243-4.243m4.242 4.242L9.88 9.88" /></svg>
                      ) : (
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" style={{ width: "20px", height: "20px" }}><path strokeLinecap="round" strokeLinejoin="round" d="M2.036 12.322a1.012 1.012 0 0 1 0-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178Z" /><path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" /></svg>
                      )}
                    </button>
                  </div>
                  <div className="auth-field" style={{ position: "relative" }}>
                    <label>Confirm Password</label>
                    <input
                      type={showPassword ? "text" : "password"}
                      placeholder="Repeat password"
                      value={confirmPass}
                      onChange={(e) => setConfirmPass(e.target.value)}
                      style={{
                        borderColor: confirmPass && confirmPass !== signupPass ? "#ef4444" : undefined
                      }}
                      required
                    />
                    <button type="button" onClick={() => setShowPassword(!showPassword)} style={{ position: "absolute", right: "12px", top: "36px", background: "none", border: "none", cursor: "pointer", color: "#64748b" }}>
                      {showPassword ? (
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" style={{ width: "20px", height: "20px" }}><path strokeLinecap="round" strokeLinejoin="round" d="M3.98 8.223A10.477 10.477 0 0 0 1.934 12C3.226 16.338 7.244 19.5 12 19.5c.993 0 1.953-.138 2.863-.395M6.228 6.228A10.451 10.451 0 0 1 12 4.5c4.756 0 8.773 3.162 10.065 7.498a10.522 10.522 0 0 1-4.293 5.774M6.228 6.228 3 3m3.228 3.228 3.65 3.65m7.894 7.894L21 21m-3.228-3.228-3.65-3.65m0 0a3 3 0 1 0-4.243-4.243m4.242 4.242L9.88 9.88" /></svg>
                      ) : (
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" style={{ width: "20px", height: "20px" }}><path strokeLinecap="round" strokeLinejoin="round" d="M2.036 12.322a1.012 1.012 0 0 1 0-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178Z" /><path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" /></svg>
                      )}
                    </button>
                  </div>
                </div>

                {confirmPass && confirmPass !== signupPass && (
                  <span className="auth-inline-warning">Passwords do not match</span>
                )}

                {/* ── Terms & Conditions Checkbox ── */}
                <div className="auth-terms-row">
                  <label className="auth-terms-label">
                    <input
                      type="checkbox"
                      checked={termsAccepted}
                      onChange={(e) => {
                        setTermsAccepted(e.target.checked);
                        setErrorMsg("");
                      }}
                      className="auth-terms-checkbox"
                    />
                    <span>
                      I have read and agree to the{" "}
                      <button
                        type="button"
                        className="auth-terms-link"
                        onClick={() => setShowTerms(true)}
                      >
                        Terms &amp; Conditions
                      </button>
                      {" "}of TRANSPO. I confirm that I am an enrolled student or staff member of IIIT Kottayam.
                    </span>
                  </label>
                </div>

                <button
                  type="submit"
                  className="auth-submit-btn signup-btn"
                  disabled={loading || !termsAccepted || (confirmPass && confirmPass !== signupPass)}
                >
                  {loading ? "Initiating OTP..." : "Continue to Email OTP Verification →"}
                </button>
              </form>
            ) : (
              <form className="auth-form" onSubmit={handleForgotRequestOtp}>
                <div className="auth-field">
                  <label>College Email for Password Reset</label>
                  <input
                    type="email"
                    placeholder="name@iiitkottayam.ac.in"
                    value={forgotMail}
                    onChange={(e) => setForgotMail(e.target.value.toLowerCase())}
                    required
                  />
                </div>
                <div className="auth-hint">
                  <span>We will send a 6-digit verification code to your email.</span>
                </div>
                <button type="submit" className="auth-submit-btn signup-btn" disabled={loading}>
                  {loading ? "Sending OTP..." : "Send Reset OTP"}
                </button>
                <div style={{ textAlign: "center", marginTop: "12px" }}>
                  <button
                    type="button"
                    className="auth-link-btn back-btn"
                    onClick={() => {
                      setTab("login");
                      setErrorMsg("");
                    }}
                  >
                    ← Back to Login
                  </button>
                </div>
              </form>
            )}
          </>
        )}

        <div className="auth-modal-footer">
          <span>Protected by IIIT Kottayam Student Welfare &amp; Trendles Initiative</span>
        </div>
      </div>

      {/* Terms & Conditions Modal */}
      <TermsModal isOpen={showTerms} onClose={() => setShowTerms(false)} />
    </div>
  );
}
