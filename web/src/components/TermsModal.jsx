import "./TermsModal.css";
import { useBackClose } from "../navHistory";

export default function TermsModal({ isOpen, onClose }) {
  useBackClose(isOpen, onClose);
  if (!isOpen) return null;

  return (
    <div className="terms-overlay" onClick={onClose}>
      <div className="terms-modal" onClick={(e) => e.stopPropagation()}>
        <div className="terms-header">
          <div className="terms-header-top">
            <img src="/transpo-logo.png" alt="Transpo" className="terms-logo" />
            <div>
              <h2 className="terms-title">Terms &amp; Conditions</h2>
              <p className="terms-subtitle">TRANSPO - IIIT Kottayam Campus Mobility Platform</p>
            </div>
          </div>
          <button className="terms-close" onClick={onClose} aria-label="Close">✕</button>
        </div>

        <div className="terms-body">

          <p className="terms-effective">
            <strong>Effective Date:</strong> August 2025 &nbsp;|&nbsp;
            <strong>Version:</strong> 1.0 &nbsp;|&nbsp;
            <strong>Operated by:</strong> Trendles, IIIT Kottayam
          </p>

          <p className="terms-intro">
            Please read these Terms and Conditions carefully before creating an account
            on TRANSPO. By checking the agreement box and completing registration, you
            acknowledge that you have read, understood, and agreed to be bound by all
            terms set out below.
          </p>

          <section className="terms-section">
            <h3>1. Eligibility</h3>
            <ul>
              <li>TRANSPO is exclusively available to currently enrolled students, faculty, and staff of the <strong>Indian Institute of Information Technology, Kottayam (IIIT Kottayam)</strong>.</li>
              <li>Registration requires a valid <strong>@iiitkottayam.ac.in</strong> institutional email address and a recognised roll number or employee ID.</li>
              <li>By registering, you confirm that the information you provide is accurate, complete, and up-to-date. Any false or misleading information may result in immediate account suspension.</li>
              <li>Accounts are personal and non-transferable. You may not register on behalf of another individual.</li>
            </ul>
          </section>

          <section className="terms-section">
            <h3>2. Account Security &amp; OTP Verification</h3>
            <ul>
              <li>Email verification via a One-Time Password (OTP) is mandatory to activate your account.</li>
              <li>OTPs are valid for <strong>5 minutes</strong> only and may not be reused after expiry or successful verification.</li>
              <li>You are solely responsible for maintaining the confidentiality of your password and account credentials.</li>
              <li>Never share your OTP, password, or account access with any third party. TRANSPO will never ask for your OTP via phone, WhatsApp, or any channel other than the portal itself.</li>
              <li>In the event of suspected unauthorised access, notify the Trendles team at <strong>trendles@iiitkottayam.ac.in</strong> immediately.</li>
              <li>TRANSPO reserves the right to terminate or suspend any account found to be in breach of security policies.</li>
            </ul>
          </section>

          <section className="terms-section">
            <h3>3. Acceptable Use</h3>
            <ul>
              <li>TRANSPO is provided solely for accessing campus bus schedules, auto/cab contact information, and contributing schedule corrections for the IIIT Kottayam community.</li>
              <li>You agree <strong>not</strong> to:
                <ul>
                  <li>Submit false, inaccurate, or fabricated bus timing corrections or auto contact details.</li>
                  <li>Attempt to reverse-engineer, scrape, or exploit the TRANSPO API or backend infrastructure.</li>
                  <li>Use automated scripts, bots, or tools to interact with the platform.</li>
                  <li>Use the platform for any commercial purpose or personal financial gain.</li>
                  <li>Harass, impersonate, or misrepresent any individual or entity on the platform.</li>
                </ul>
              </li>
              <li>Any violation may result in permanent account suspension and referral to the IIIT Kottayam Student Welfare Committee.</li>
            </ul>
          </section>

          <section className="terms-section">
            <h3>4. Data Collection &amp; Privacy</h3>
            <ul>
              <li>TRANSPO collects the following personal data upon registration: full name, roll number, institutional email address, and optional phone number.</li>
              <li>This information is stored securely and used exclusively for account authentication, attributing verified contributions, and platform communication.</li>
              <li>Your personal data will <strong>not</strong> be sold, rented, or shared with any third party outside of IIIT Kottayam and Trendles operations.</li>
              <li>You may request deletion of your account by contacting <strong>trendles@iiitkottayam.ac.in</strong>. Requests will be processed within 14 working days.</li>
              <li>TRANSPO does not use cookies for tracking or advertising purposes.</li>
            </ul>
          </section>

          <section className="terms-section">
            <h3>5. Community Contributions &amp; Points System</h3>
            <ul>
              <li>Registered users may submit bus schedule corrections and suggest auto/cab contact additions, reviewed by the TRANSPO admin team before publication.</li>
              <li>Verified contributions are rewarded with <strong>10 Contribution Points</strong> per accepted submission.</li>
              <li>Contribution points are non-monetary, non-transferable, and hold no financial value.</li>
              <li>Repeated submission of false data may lead to permanent disqualification and/or account suspension.</li>
            </ul>
          </section>

          <section className="terms-section">
            <h3>6. Disclaimer of Liability</h3>
            <ul>
              <li>TRANSPO provides bus schedules and transport contact information on a best-effort, community-maintained basis. Data may not always reflect real-time changes by transport operators.</li>
              <li>TRANSPO and Trendles are <strong>not liable</strong> for any inconvenience, loss, or damage arising from reliance on schedule information displayed on the platform.</li>
              <li>TRANSPO is not affiliated with or endorsed by KSRTC, private bus operators, auto drivers, or cab service providers listed on the platform.</li>
              <li>The platform is provided "as is" without warranties of any kind, including but not limited to uptime, data accuracy, or fitness for a particular purpose.</li>
            </ul>
          </section>

          <section className="terms-section">
            <h3>7. Intellectual Property</h3>
            <ul>
              <li>All design, branding, source code, and content of TRANSPO is the intellectual property of <strong>Trendles, IIIT Kottayam</strong>.</li>
              <li>You may not reproduce, distribute, or create derivative works from any part of TRANSPO without prior written consent from the Trendles team.</li>
              <li>The IIIT Kottayam logo is used under institutional permission.</li>
            </ul>
          </section>

          <section className="terms-section">
            <h3>8. Modifications to Terms</h3>
            <ul>
              <li>Trendles reserves the right to update these Terms at any time. Changes will be communicated via the platform or institutional email.</li>
              <li>Continued use of TRANSPO after any modification constitutes acceptance of the revised terms.</li>
            </ul>
          </section>

          <section className="terms-section">
            <h3>9. Governing Law</h3>
            <ul>
              <li>These terms are governed by the laws of India. Any disputes shall be subject to the exclusive jurisdiction of courts in Kerala, India.</li>
            </ul>
          </section>

          <section className="terms-section">
            <h3>10. Contact</h3>
            <p>For questions, data requests, or to report a security concern:</p>
            <ul>
              <li><strong>Email:</strong> trendles@iiitkottayam.ac.in</li>
              <li><strong>Institution:</strong> Indian Institute of Information Technology, Kottayam, Kerala - 686 635</li>
            </ul>
          </section>

        </div>

        <div className="terms-footer">
          <p>By registering, you confirm that you have read and agree to all terms above.</p>
          <button className="terms-accept-btn" onClick={onClose}>
            I Have Read &amp; Understood
          </button>
        </div>
      </div>
    </div>
  );
}
