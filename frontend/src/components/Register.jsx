import { useState } from "react";
import {
  Activity,
  CheckCircle2,
  ChevronRight,
  HeartPulse,
  Lock,
  Mail,
  ShieldCheck,
  Sparkles,
  UserPlus,
  UserRound,
} from "lucide-react";

import api, { getApiErrorMessage } from "../api";
import doctorHero from "../assets/doctor-hero.svg";

function Register({ onRegisterSuccess, onLogin }) {
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const handleRegister = async (e) => {
    e.preventDefault();

    setError("");
    setSuccess("");

    if (
      !fullName.trim() ||
      !email.trim() ||
      !password ||
      !confirmPassword
    ) {
      setError("Please fill in all fields.");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    if (password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    try {
      setLoading(true);

      const response = await api.post(
        "/auth/register",
        {
          full_name: fullName.trim(),
          email: email.trim(),
          password,
        }
      );

      setSuccess(
        response.data.message ||
          "Registration successful."
      );

      setFullName("");
      setEmail("");
      setPassword("");
      setConfirmPassword("");

      setTimeout(() => {
        onRegisterSuccess();
      }, 1000);

    } catch (error) {
      const message = getApiErrorMessage(
        error,
        "Registration failed. Please try again."
      );

      setError(message);

    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-page">
      <header className="auth-topbar">
        <div className="auth-topbar-inner">
          <div className="auth-topbar-brand">
            <span className="auth-brand-icon">
              <HeartPulse size={21} aria-hidden="true" />
            </span>
            <span>
              <strong>MediDetect AI</strong>
              <small>Healthcare workspace</small>
            </span>
          </div>
          <div className="auth-topbar-action">
            <span>Already have an account?</span>
            <button type="button" onClick={onLogin}>
              Sign in
              <ChevronRight size={16} aria-hidden="true" />
            </button>
          </div>
        </div>
      </header>
      <div className="auth-container">

        {/* ==================================================
            LEFT BRAND PANEL
            ================================================== */}

        <section className="auth-brand-panel">

          <div>

            {/* Brand */}

            <div className="auth-brand">

              <div className="auth-brand-icon">
                <Activity size={25} />
              </div>

              <div>
                <h1>MediDetect AI</h1>
                <p>
                  AI HEALTHCARE SCREENING PLATFORM
                </p>
              </div>

            </div>

            {/* Introduction */}

            <div className="auth-brand-content">

              <div className="auth-eyebrow">
                <Sparkles size={13} />
                SUPPORTIVE DIGITAL HEALTHCARE
              </div>

              <h2>
                Your health,
                <br />
                <span>smarter insights.</span>
              </h2>

              <p>
                Create a secure MediDetect AI account
                to access AI-assisted symptom screening,
                X-ray analysis, and your personal
                screening history.
              </p>

              {/* Features */}

              <div className="auth-features">

                <div className="auth-feature">
                  <div className="auth-feature-icon">
                    <CheckCircle2 size={15} />
                  </div>

                  <span>
                    Personalized screening history
                  </span>
                </div>

                <div className="auth-feature">
                  <div className="auth-feature-icon">
                    <CheckCircle2 size={15} />
                  </div>

                  <span>
                    Symptom-based AI screening
                  </span>
                </div>

                <div className="auth-feature">
                  <div className="auth-feature-icon">
                    <CheckCircle2 size={15} />
                  </div>

                  <span>
                    X-ray image analysis
                  </span>
                </div>

                <div className="auth-feature">
                  <div className="auth-feature-icon">
                    <CheckCircle2 size={15} />
                  </div>

                  <span>
                    Secure account authentication
                  </span>
                </div>

              </div>

              <div className="auth-illustration">
                <img
                  src={doctorHero}
                  alt="Illustration of a healthcare professional using digital screening tools"
                />
              </div>
            </div>

          </div>

          {/* Footer */}

          <div className="auth-brand-footer">

            <ShieldCheck size={13} />

            <span>
              Secure authentication • AI screening support
            </span>

          </div>

        </section>

        {/* ==================================================
            RIGHT REGISTER PANEL
            ================================================== */}

        <section className="auth-form-panel">

          <div className="auth-card">

            {/* Brand */}

            <div className="auth-logo">

              <div className="auth-logo-icon">
                <UserPlus size={21} />
              </div>

              <div>
                <h1>MediDetect AI</h1>
                <p>
                  Healthcare Screening Platform
                </p>
              </div>

            </div>

            {/* Heading */}

            <div className="auth-heading">

              <h2>Create your account</h2>

              <p>
                Set up your account to access
                MediDetect AI screening tools.
              </p>

            </div>

            {/* Error */}

            {error && (
              <div
                className="auth-error"
                role="alert"
              >
                {error}
              </div>
            )}

            {/* Success */}

            {success && (
              <div
                className="auth-success"
                role="status"
              >
                {success}
              </div>
            )}

            {/* Form */}

            <form onSubmit={handleRegister}>

              {/* Full Name */}

              <div className="auth-field">

                <label htmlFor="register-name">
                  Full name
                </label>

                <div className="auth-input-wrapper">

                  <UserRound size={18} />

                  <input
                    id="register-name"
                    type="text"
                    placeholder="Enter your full name"
                    value={fullName}
                    onChange={(e) =>
                      setFullName(e.target.value)
                    }
                    autoComplete="name"
                    disabled={loading}
                  />

                </div>

              </div>

              {/* Email */}

              <div className="auth-field">

                <label htmlFor="register-email">
                  Email address
                </label>

                <div className="auth-input-wrapper">

                  <Mail size={18} />

                  <input
                    id="register-email"
                    type="email"
                    placeholder="you@example.com"
                    value={email}
                    onChange={(e) =>
                      setEmail(e.target.value)
                    }
                    autoComplete="email"
                    disabled={loading}
                  />

                </div>

              </div>

              {/* Password */}

              <div className="auth-field">

                <label htmlFor="register-password">
                  Password
                </label>

                <div className="auth-input-wrapper">

                  <Lock size={18} />

                  <input
                    id="register-password"
                    type="password"
                    placeholder="Minimum 8 characters"
                    value={password}
                    onChange={(e) =>
                      setPassword(e.target.value)
                    }
                    autoComplete="new-password"
                    disabled={loading}
                  />

                </div>

              </div>

              {/* Confirm Password */}

              <div className="auth-field">

                <label htmlFor="register-confirm-password">
                  Confirm password
                </label>

                <div className="auth-input-wrapper">

                  <Lock size={18} />

                  <input
                    id="register-confirm-password"
                    type="password"
                    placeholder="Re-enter your password"
                    value={confirmPassword}
                    onChange={(e) =>
                      setConfirmPassword(e.target.value)
                    }
                    autoComplete="new-password"
                    disabled={loading}
                  />

                </div>

              </div>

              {/* Submit */}

              <button
                type="submit"
                className="auth-submit"
                disabled={loading}
              >
                {loading ? (
                  <>
                    <span
                      className="auth-loading-dot"
                      aria-hidden="true"
                    />
                    Creating account...
                  </>
                ) : (
                  <>
                    <UserPlus size={16} />
                    Create Account
                  </>
                )}
              </button>

            </form>

            {/* Login */}

            <div className="auth-switch">

              <span>
                Already have an account?
              </span>

              <button
                type="button"
                onClick={onLogin}
                disabled={loading}
              >
                Sign In
              </button>

            </div>

            {/* Disclaimer */}

            <div className="auth-disclaimer">
              MediDetect AI provides AI-based screening
              information for informational purposes.
              It does not provide a medical diagnosis
              and does not replace evaluation by a
              qualified healthcare professional.
            </div>

          </div>

        </section>

      </div>

    </div>
  );
}

export default Register;