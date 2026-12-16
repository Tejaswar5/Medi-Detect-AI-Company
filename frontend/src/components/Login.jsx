import { useState } from "react";
import {
  Activity,
  CheckCircle2,
  ChevronRight,
  HeartPulse,
  Lock,
  LogIn,
  Mail,
  ShieldCheck,
  Sparkles,
} from "lucide-react";

import api, { getApiErrorMessage } from "../api";
import patientCare from "../assets/patient-care.svg";

function Login({ onLogin, onRegister }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleLogin = async (e) => {
    e.preventDefault();

    setError("");

    if (!email.trim() || !password) {
      setError("Please enter your email and password.");
      return;
    }

    try {
      setLoading(true);

      const response = await api.post(
        "/auth/login",
        {
          email: email.trim(),
          password,
        }
      );

      const { access_token, user } = response.data;

      localStorage.setItem(
        "medidetect_token",
        access_token
      );

      localStorage.setItem(
        "medidetect_user",
        JSON.stringify(user)
      );

      onLogin(user);

    } catch (error) {
      const message = getApiErrorMessage(
        error,
        "Login failed. Please check your credentials."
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
            <span>New to MediDetect?</span>
            <button type="button" onClick={onRegister}>
              Create account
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


            {/* Main introduction */}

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
                MediDetect AI combines machine learning,
                medical image analysis, and AI-generated
                health information to support early
                screening workflows.
              </p>


              {/* Features */}

              <div className="auth-features">

                <div className="auth-feature">

                  <div className="auth-feature-icon">
                    <CheckCircle2 size={15} />
                  </div>

                  <span>
                    AI-powered symptom screening
                  </span>

                </div>


                <div className="auth-feature">

                  <div className="auth-feature-icon">
                    <CheckCircle2 size={15} />
                  </div>

                  <span>
                    X-ray analysis with Grad-CAM
                  </span>

                </div>


                <div className="auth-feature">

                  <div className="auth-feature-icon">
                    <CheckCircle2 size={15} />
                  </div>

                  <span>
                    Secure patient screening history
                  </span>

                </div>


                <div className="auth-feature">

                  <div className="auth-feature-icon">
                    <CheckCircle2 size={15} />
                  </div>

                  <span>
                    AI-assisted health information
                  </span>

                </div>

              </div>

              <div className="auth-illustration">
                <img
                  src={patientCare}
                  alt="Illustration of a doctor discussing care with a patient"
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
            RIGHT LOGIN PANEL
            ================================================== */}

        <section className="auth-form-panel">

          <div className="auth-card">

            {/* Login heading */}

            <div className="auth-logo">

              <div className="auth-logo-icon">
                <LogIn size={21} />
              </div>

              <div>
                <h1>MediDetect AI</h1>
                <p>
                  Healthcare Screening Platform
                </p>
              </div>

            </div>


            <div className="auth-heading">

              <h2>
                Welcome back
              </h2>

              <p>
                Sign in to continue to your
                healthcare screening dashboard.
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


            {/* Form */}

            <form onSubmit={handleLogin}>

              {/* Email */}

              <div className="auth-field">

                <label htmlFor="login-email">
                  Email address
                </label>

                <div className="auth-input-wrapper">

                  <Mail size={18} />

                  <input
                    id="login-email"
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

                <label htmlFor="login-password">
                  Password
                </label>

                <div className="auth-input-wrapper">

                  <Lock size={18} />

                  <input
                    id="login-password"
                    type="password"
                    placeholder="Enter your password"
                    value={password}
                    onChange={(e) =>
                      setPassword(e.target.value)
                    }
                    autoComplete="current-password"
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

                    Signing in...
                  </>
                ) : (
                  <>
                    <LogIn size={16} />

                    Sign In
                  </>
                )}

              </button>

            </form>


            {/* Register */}

            <div className="auth-switch">

              <span>
                Don't have an account?
              </span>

              <button
                type="button"
                onClick={onRegister}
                disabled={loading}
              >
                Create Account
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

export default Login;