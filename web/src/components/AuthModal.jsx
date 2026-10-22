import React, { useState } from "react";
import "./AuthModal.css";
import TermsModal from "./TermsModal";
import { useBackClose } from "../navHistory";
import { GoogleOAuthProvider, GoogleLogin } from "@react-oauth/google";
import { DotLottieReact } from "@lottiefiles/dotlottie-react";

const API_BASE = import.meta.env.VITE_API_BASE || "/api";

export default function AuthModal({ isOpen, onClose, onAuthSuccess, message }) {
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [smtpStatus, setSmtpStatus] = useState(null);

  // Form State
  const [email, setEmail] = useState("");
  const [otp, setOtp] = useState("");
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [userType, setUserType] = useState("");
  const [termsAccepted, setTermsAccepted] = useState(false);
  const [tempToken, setTempToken] = useState("");
  const [showTerms, setShowTerms] = useState(false);
  useBackClose(isOpen, onClose);

  if (!isOpen) return null;

  const resetState = () => {
    setStep(1);
    setEmail("");
    setOtp("");
    setFullName("");
    setPhone("");
    setUserType("");
    setTermsAccepted(false);
    setTempToken("");
    setErrorMsg("");
    setSmtpStatus(null);
  };

  const handleCloseModal = () => {
    resetState();
    onClose();
  };

  const handleGoogleSuccess = async (credentialResponse) => {
    setLoading(true);
    setErrorMsg("");
    try {
      const res = await fetch(`${API_BASE}/auth/google/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ credential: credentialResponse.credential }),
      });
      if (res.ok) {
        const data = await res.json();
        if (data.is_new) {
          setTempToken(data.temp_token);
          setEmail(data.email);
          setFullName(data.name || "");
          setStep(3); // Go to Profile Setup
        } else {
          localStorage.setItem("transpo_user", JSON.stringify(data.user));
          onAuthSuccess(data.user);
          handleCloseModal();
        }
      } else {
        const err = await res.json();
        setErrorMsg(err.detail || "Google login failed.");
      }
    } catch (err) {
      setErrorMsg("Unable to connect to server for Google login.");
    } finally {
      setLoading(false);
    }
  };

  const handleSendOtp = async (e) => {
    e.preventDefault();
    if (!email.trim() || !email.includes("@")) {
      setErrorMsg("Please enter a valid email address.");
      return;
    }
    setLoading(true);
    setErrorMsg("");
    setSmtpStatus({ type: "info", text: "Connecting to server to send OTP..." });

    try {
      const res = await fetch(`${API_BASE}/auth/send-otp/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          college_mail_id: email.trim(),
          name: "User",
          intent: "login" // custom intent to bypass strict signup/reset checks
        })
      });

      if (res.ok) {
        const data = await res.json();
        if (data.status === "success") {
          setSmtpStatus({ type: "success", text: `✓ Verification code sent to ${email.trim()}.` });
        } else if (data.status === "unconfigured") {
          setSmtpStatus({ type: "warning", text: `⚠️ SMTP not configured. (Check backend terminal for OTP)` });
        } else {
          let userSafeMsg = data.message;
          if (data.message && typeof data.message === "string" && data.message.includes("SMTP Delivery Failed")) {
            const errCodeMatch = data.message.match(/\b\d{3}\b/);
            const errCode = errCodeMatch ? errCodeMatch[0] : "SYS";
            userSafeMsg = `Failed to dispatch verification email. Please try again later (Code: E${errCode}).`;
            console.error("[Transpo Dev Log] Actual Mailer Error:", data.message);
          }
          setSmtpStatus({ type: "error", text: `⚠️ ${userSafeMsg}` });
        }
        setStep(2); // Go to OTP verification
      } else {
        const err = await res.json();
        setErrorMsg(err.detail || "Failed to send OTP.");
        setSmtpStatus(null);
      }
    } catch (err) {
      setErrorMsg("Unable to connect to server.");
      setSmtpStatus(null);
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyOtp = async (e) => {
    e.preventDefault();
    if (otp.length !== 6) {
      setErrorMsg("Please enter the 6-digit OTP.");
      return;
    }
    setLoading(true);
    setErrorMsg("");

    try {
      const res = await fetch(`${API_BASE}/auth/verify-otp/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          college_mail_id: email.trim(),
          otp_code: otp,
        }),
      });

      if (res.ok) {
        const data = await res.json();
        if (data.is_new) {
          setTempToken(data.temp_token);
          setStep(3); // Go to Profile Setup
        } else {
          localStorage.setItem("transpo_user", JSON.stringify(data.user));
          onAuthSuccess(data.user);
          handleCloseModal();
        }
      } else {
        const err = await res.json();
        setErrorMsg(err.detail || "Invalid OTP code.");
      }
    } catch (err) {
      setErrorMsg("Unable to connect to server.");
    } finally {
      setLoading(false);
    }
  };

  const handleCompleteProfile = async (e) => {
    e.preventDefault();
    if (!fullName.trim()) {
      setErrorMsg("Please enter what you'd like us to call you.");
      return;
    }
    if (!termsAccepted) {
      setErrorMsg("You must accept the Terms & Conditions.");
      return;
    }

    setLoading(true);
    setErrorMsg("");

    try {
      const res = await fetch(`${API_BASE}/auth/complete-profile/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          temp_token: tempToken,
          full_name: fullName.trim(),
          phone_number: phone.trim() || "N/A",
          user_type: userType || "Guest",
        }),
      });

      if (res.ok) {
        const user = await res.json();
        localStorage.setItem("transpo_user", JSON.stringify(user));
        onAuthSuccess(user);
        handleCloseModal();
      } else {
        const err = await res.json();
        setErrorMsg(err.detail || "Profile completion failed.");
      }
    } catch (err) {
      setErrorMsg("Unable to connect to server.");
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

        <div className="auth-modal-header">
          {step === 1 && (
            <>
              <img src="/transpo-logo.png" alt="Transpo Emblem" className="auth-modal-logo" />
              {message ? (
                <div className="auth-custom-msg" style={{ margin: '0 0 15px 0', padding: '10px 12px', backgroundColor: '#eef2ff', color: '#4338ca', borderRadius: '8px', fontSize: '13.5px', border: '1px solid #c7d2fe', lineHeight: '1.4' }}>
                  {message}
                </div>
              ) : (
                <>
                  <h3>Welcome to Transpo!</h3>
                  <p>Sign in or create an account to get started.</p>
                </>
              )}
            </>
          )}
          {step === 2 && (
            <>
              <div style={{ width: '100%', height: '25vh', minHeight: '180px', maxHeight: '250px', margin: '0 auto', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                <DotLottieReact
                  src="https://lottie.host/95420f6b-ad39-4139-91f9-076bf442c131/bOOwivFWZd.lottie"
                  loop
                  autoplay
                  style={{ width: '100%', height: '100%', objectFit: 'contain' }}
                />
              </div>
            </>
          )}
          {step === 3 && (
            <>
              <div style={{ width: '100%', height: '25vh', minHeight: '180px', maxHeight: '250px', margin: '0 auto -10px', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                <DotLottieReact
                  src="https://lottie.host/6ff3ed68-2155-45ff-af4e-e9a9b93755fd/M6GeVnzox5.lottie"
                  loop
                  autoplay
                  style={{ width: '100%', height: '100%', objectFit: 'contain' }}
                />
              </div>
              <p style={{ marginTop: '10px' }}>What suites you the most?</p>
            </>
          )}
          {step === 4 && (
            <>
              <div style={{ width: '100%', height: '25vh', minHeight: '180px', maxHeight: '250px', margin: '0 auto -10px', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                <DotLottieReact
                  src="https://lottie.host/331bc150-9ccf-44db-be0b-e0c8c1eded35/GLjxU7gXPp.lottie"
                  loop
                  autoplay
                  style={{ width: '100%', height: '100%', objectFit: 'contain' }}
                />
              </div>
              <p style={{ marginTop: '10px' }}>Let's finish setting up your profile!</p>
            </>
          )}
        </div>

        {errorMsg && <div className="auth-error-banner"><span>!</span> {errorMsg}</div>}

        <div className="auth-step-container">
          {/* STEP 1: Email or Google */}
          {step === 1 && (
            <div className="auth-step slide-in">
              <div style={{ display: "flex", flexDirection: "column", alignItems: "center", marginBottom: "20px" }}>
                <GoogleOAuthProvider clientId={import.meta.env.VITE_GOOGLE_CLIENT_ID || "GOOGLE_CLIENT_ID"}>
                  <GoogleLogin
                    onSuccess={handleGoogleSuccess}
                    onError={() => setErrorMsg("Google login failed")}
                    useOneTap
                    theme="outline"
                    shape="pill"
                    text="continue_with"
                    size="large"
                    width="100%"
                  />
                </GoogleOAuthProvider>
                <small style={{ marginTop: "8px", color: "var(--text-secondary)", fontSize: "0.85rem", textAlign: "center" }}>
                  (Institute domain @iiitkottayam.ac.in is preferred)
                </small>
              </div>

              <div className="auth-divider">
                <span>OR</span>
              </div>

              <form className="auth-form" onSubmit={handleSendOtp}>
                <div className="auth-field">
                  <label>Email Address</label>
                  <input
                    type="email"
                    placeholder="name@iiitkottayam.ac.in"
                    value={email}
                    onChange={(e) => setEmail(e.target.value.toLowerCase())}
                    autoFocus
                    required
                  />
                </div>
                <button type="submit" className="auth-submit-btn" disabled={loading}>
                  {loading ? "Sending..." : "Continue with Email"}
                </button>
              </form>
            </div>
          )}

          {/* STEP 2: OTP Verification */}
          {step === 2 && (
            <div className="auth-step slide-in">
              <div className="auth-otp-status-wrapper">
                {smtpStatus && (
                  <div className={`auth-smtp-status ${smtpStatus.type}`}>
                    {smtpStatus.text}
                  </div>
                )}
              </div>

              <form className="auth-form" onSubmit={handleVerifyOtp}>
                <div className="auth-otp-input-wrapper">
                  <label>Enter 6-Digit Security Code</label>
                  <input
                    type="text"
                    maxLength={6}
                    placeholder="••••••"
                    value={otp}
                    onChange={(e) => {
                      const val = e.target.value.replace(/[^0-9]/g, "");
                      setOtp(val);
                      setErrorMsg("");
                    }}
                    autoFocus
                    className="auth-otp-input"
                    required
                  />
                </div>
                <button
                  type="submit"
                  className="auth-submit-btn"
                  disabled={loading || otp.length !== 6}
                >
                  {loading ? "Verifying..." : "Verify Code"}
                </button>

                <div className="auth-step-footer">
                  <button type="button" className="auth-link-btn" onClick={() => { setStep(1); setOtp(""); setErrorMsg(""); }}>
                    ← Use a different email
                  </button>
                </div>
              </form>
            </div>
          )}

          {/* STEP 3: User Type */}
          {step === 3 && (
            <div className="auth-step slide-in">
              <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
                {['Student', 'Staff', 'Guest'].map((type) => (
                  <button
                    key={type}
                    type="button"
                    className="auth-submit-btn"
                    style={{ background: userType === type ? 'var(--primary)' : 'var(--surface-2)', color: userType === type ? '#fff' : 'var(--text-primary)', border: '1px solid var(--border)' }}
                    onClick={() => {
                      setUserType(type);
                      setStep(4);
                    }}
                  >
                    I am a {type}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* STEP 4: Profile Setup */}
          {step === 4 && (
            <div className="auth-step slide-in">
              <form className="auth-form" onSubmit={handleCompleteProfile}>
                <div className="auth-field">
                  <label>What should we call you?</label>
                  <input
                    type="text"
                    placeholder="Your Full Name"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    autoFocus
                    required
                  />
                </div>

                <div className="auth-field">
                  <label>Mobile Number</label>
                  <input
                    type="tel"
                    placeholder="e.g. 9876543210"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                  />
                </div>

                <div className="auth-terms-row" style={{ marginTop: "20px", marginBottom: "20px" }}>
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
                      I agree to the{" "}
                      <button
                        type="button"
                        className="auth-terms-link inline-btn"
                        onClick={() => setShowTerms(true)}
                      >
                        Terms &amp; Conditions
                      </button>
                    </span>
                  </label>
                </div>

                <button
                  type="submit"
                  className="auth-submit-btn"
                  disabled={loading || !termsAccepted}
                >
                  {loading ? "Creating Profile..." : "Complete Setup"}
                </button>
              </form>
            </div>
          )}
        </div>

        <div className="auth-modal-footer">
          <span>Protected by IIIT Kottayam Student Welfare &amp; Trendles Initiative</span>
        </div>
      </div>

      <TermsModal isOpen={showTerms} onClose={() => setShowTerms(false)} />
    </div>
  );
}
