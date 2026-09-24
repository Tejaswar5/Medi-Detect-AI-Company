import { useState } from "react";
import {
  Activity,
  Brain,
  ChevronRight,
  HeartPulse,
  LayoutDashboard,
  ScanLine,
  ShieldCheck,
  Stethoscope,
  UserRound,
  History,
  LogOut,
} from "lucide-react";

import "./App.css";

import Login from "./components/Login";
import Register from "./components/Register";

import SymptomScreening from "./components/SymptomScreening";
import XRayScreening from "./components/XRayScreening";
import ScreeningHistory from "./components/ScreeningHistory";


function App() {
  // ==================================================
  // AUTHENTICATION STATE
  // ==================================================

  const [authPage, setAuthPage] = useState("login");

  const [currentUser, setCurrentUser] = useState(() => {
    const savedUser = localStorage.getItem("medidetect_user");

    try {
      return savedUser ? JSON.parse(savedUser) : null;
    } catch {
      return null;
    }
  });

  // ==================================================
  // APPLICATION STATE
  // ==================================================

  const [activePage, setActivePage] = useState("dashboard");


  // ==================================================
  // NAVIGATION
  // ==================================================

  const navigation = [
    {
      id: "dashboard",
      label: "Dashboard",
      icon: LayoutDashboard,
    },
    {
      id: "symptom",
      label: "Symptom Screening",
      icon: Brain,
    },
    {
      id: "xray",
      label: "X-Ray Screening",
      icon: ScanLine,
    },
    {
      id: "history",
      label: "Screening History",
      icon: History,
    },
  ];


  // ==================================================
  // LOGIN
  // ==================================================

  const handleLogin = (user) => {
    setCurrentUser(user);
    setAuthPage("authenticated");
    setActivePage("dashboard");
  };


  // ==================================================
  // REGISTER SUCCESS
  // ==================================================

  const handleRegisterSuccess = () => {
    setAuthPage("login");
  };


  // ==================================================
  // LOGOUT
  // ==================================================

  const handleLogout = () => {
    localStorage.removeItem("medidetect_token");
    localStorage.removeItem("medidetect_user");

    setCurrentUser(null);
    setAuthPage("login");
    setActivePage("dashboard");
  };


  // ==================================================
  // AUTHENTICATION GATE
  // ==================================================

  if (!currentUser) {

    if (authPage === "register") {
      return (
        <Register
          onRegisterSuccess={handleRegisterSuccess}
          onLogin={() => setAuthPage("login")}
        />
      );
    }

    return (
      <Login
        onLogin={handleLogin}
        onRegister={() => setAuthPage("register")}
      />
    );
  }


  // ==================================================
  // MAIN APPLICATION
  // ==================================================

  return (
    <div className="app-shell">

      {/* ==================================================
          SIDEBAR
      ================================================== */}

      <aside className="sidebar">

        {/* BRAND */}

        <div className="brand">

          <div className="brand-mark">
            <HeartPulse size={22} />
          </div>

          <div>
            <h1>MediDetect AI</h1>
            <p>Healthcare Intelligence</p>
          </div>

        </div>


        {/* SECTION LABEL */}

        <div className="sidebar-section-label">
          SCREENING
        </div>


        {/* NAVIGATION */}

        <nav className="navigation">

          {navigation.map((item) => {

            const Icon = item.icon;
            const active = activePage === item.id;

            return (
              <button
                key={item.id}
                className={`nav-item ${
                  active ? "active" : ""
                }`}
                onClick={() => setActivePage(item.id)}
              >

                <Icon size={19} />

                <span>{item.label}</span>

                {active && (
                  <ChevronRight
                    size={16}
                    className="nav-arrow"
                  />
                )}

              </button>
            );

          })}

        </nav>


        {/* ==================================================
            SIDEBAR BOTTOM
        ================================================== */}

        <div className="sidebar-bottom">

          {/* SECURITY CARD */}

          <div className="security-card">

            <ShieldCheck size={18} />

            <div>
              <strong>Secure Screening</strong>
              <span>AI-assisted analysis</span>
            </div>

          </div>


          {/* LOGGED-IN USER */}

          <div className="sidebar-user">

            <div className="user-avatar">
              <UserRound size={18} />
            </div>

            <div className="sidebar-user-info">

              <strong>
                {currentUser.full_name}
              </strong>

              <span>
                {currentUser.email}
              </span>

            </div>

          </div>


          {/* LOGOUT */}

          <button
            className="logout-button"
            onClick={handleLogout}
          >
            <LogOut size={16} />
            <span>Logout</span>
          </button>

        </div>

      </aside>


      {/* ==================================================
          MAIN CONTENT
      ================================================== */}

      <main className="main-content">

        {/* TOPBAR */}

        <header className="topbar">

          <div>

            <div className="breadcrumb">

              MediDetect AI

              <span>/</span>

              {activePage === "dashboard"
                ? "Dashboard"
                : activePage === "symptom"
                ? "Symptom Screening"
                : activePage === "xray"
                ? "X-Ray Screening"
                : "Screening History"}

            </div>


            <h2>

              {activePage === "dashboard"
                ? "Healthcare Screening Dashboard"
                : activePage === "symptom"
                ? "Symptom-Based Screening"
                : activePage === "xray"
                ? "X-Ray Screening"
                : "Screening History"}

            </h2>

          </div>


          {/* SYSTEM STATUS */}

          <div className="status-badge">

            <span className="status-dot"></span>

            AI System Online

          </div>

        </header>


        {/* ==================================================
            DASHBOARD
        ================================================== */}

        {activePage === "dashboard" && (
          <Dashboard
            onSymptom={() => setActivePage("symptom")}
            onXray={() => setActivePage("xray")}
          />
        )}


        {/* ==================================================
            SYMPTOM SCREENING
        ================================================== */}

        {activePage === "symptom" && (
          <SymptomScreening
            onBack={() => setActivePage("dashboard")}
          />
        )}


        {/* ==================================================
            X-RAY SCREENING
        ================================================== */}

        {activePage === "xray" && (
          <XRayScreening
            onBack={() => setActivePage("dashboard")}
          />
        )}


        {/* ==================================================
            HISTORY
        ================================================== */}

        {activePage === "history" && (
          <ScreeningHistory
            onBack={() => setActivePage("dashboard")}
          />
        )}

      </main>

    </div>
  );
}


/* =========================================================
   DASHBOARD
========================================================= */

function Dashboard({ onSymptom, onXray }) {

  return (
    <div className="page-content">

      {/* WELCOME */}

      <section className="welcome-panel">

        <div>

          <div className="eyebrow">

            <Activity size={15} />

            AI HEALTHCARE PLATFORM

          </div>


          <h3>

            Early disease screening,
            <br />
            powered by AI.

          </h3>


          <p>

            Analyze reported symptoms or chest X-rays
            using machine-learning based screening
            models and receive general health guidance.

          </p>

        </div>


        <div className="welcome-icon">

          <Stethoscope
            size={70}
            strokeWidth={1.2}
          />

        </div>

      </section>


      {/* SCREENING SECTION */}

      <section className="section-heading">

        <div>

          <span>
            SCREENING MODULES
          </span>

          <h3>
            Choose a screening method
          </h3>

        </div>


        <p>
          Select the analysis pathway you want to use.
        </p>

      </section>


      {/* SCREENING CARDS */}

      <section className="screening-grid">

        {/* SYMPTOM */}

        <button
          className="screening-card"
          onClick={onSymptom}
        >

          <div className="card-icon cyan">

            <Brain size={25} />

          </div>


          <div className="card-content">

            <div className="card-label">
              NLP + MACHINE LEARNING
            </div>


            <h4>
              Symptom Screening
            </h4>


            <p>

              Enter patient information and reported
              symptoms to generate an AI-based screening
              result.

            </p>


            <div className="card-footer">

              <span>
                Start screening
              </span>

              <ChevronRight size={18} />

            </div>

          </div>

        </button>


        {/* X-RAY */}

        <button
          className="screening-card"
          onClick={onXray}
        >

          <div className="card-icon emerald">

            <ScanLine size={25} />

          </div>


          <div className="card-content">

            <div className="card-label">
              COMPUTER VISION
            </div>


            <h4>
              X-Ray Screening
            </h4>


            <p>

              Upload a chest X-ray for AI image
              analysis with disease prediction and
              Grad-CAM visualization.

            </p>


            <div className="card-footer">

              <span>
                Upload X-ray
              </span>

              <ChevronRight size={18} />

            </div>

          </div>

        </button>

      </section>


      {/* INFORMATION CARDS */}

      <section className="info-grid">

        <div className="info-card">

          <Brain size={20} />

          <div>

            <strong>
              Machine Learning
            </strong>

            <p>
              Random Forest, XGBoost and DenseNet121
              screening models.
            </p>

          </div>

        </div>


        <div className="info-card">

          <ScanLine size={20} />

          <div>

            <strong>
              Explainable AI
            </strong>

            <p>
              Grad-CAM helps visualize model attention
              on X-ray images.
            </p>

          </div>

        </div>


        <div className="info-card">

          <ShieldCheck size={20} />

          <div>

            <strong>
              General Guidance
            </strong>

            <p>
              AI-generated informational recommendations
              with medical disclaimers.
            </p>

          </div>

        </div>

      </section>


      {/* DISCLAIMER */}

      <div className="disclaimer">

        <ShieldCheck size={16} />

        <span>

          MediDetect AI provides AI-based screening
          information for educational and informational
          purposes only. It is not a medical diagnosis
          or a substitute for professional medical care.

        </span>

      </div>

    </div>
  );
}


export default App;