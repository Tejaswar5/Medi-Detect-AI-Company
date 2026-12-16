import { useEffect, useState } from "react";
import {
  Activity,
  ArrowUpRight,
  BarChart3,
  Brain,
  CalendarDays,
  ChevronRight,
  ClipboardList,
  FileText,
  HeartPulse,
  LayoutDashboard,
  LogOut,
  Menu,
  RefreshCw,
  ScanLine,
  Settings,
  ShieldCheck,
  UserRound,
  UsersRound,
} from "lucide-react";

import "./HealthcareRedesign.css";
import doctorHero from "./assets/doctor-hero.svg";
import Login from "./components/Login";
import Register from "./components/Register";
import SymptomScreening from "./components/SymptomScreening";
import XRayScreening from "./components/XRayScreening";
import ScreeningHistory from "./components/ScreeningHistory";
import api from "./api";

const navigation = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "symptom", label: "Symptom Screening", icon: Brain },
  { id: "xray", label: "X-ray Analysis", icon: ScanLine },
  { id: "patients", label: "Patient Management", icon: UsersRound },
  { id: "history", label: "Screening History", icon: ClipboardList },
  { id: "insights", label: "AI Insights", icon: BarChart3 },
  { id: "reports", label: "Reports", icon: FileText },
];

const accountNavigation = [
  { id: "profile", label: "Profile", icon: UserRound },
  { id: "settings", label: "Settings", icon: Settings },
];

const pageLabels = {
  dashboard: "Dashboard",
  symptom: "Symptom Screening",
  xray: "X-ray Analysis",
  patients: "Patient Management",
  history: "Screening History",
  insights: "AI Insights",
  reports: "Reports",
  profile: "Profile",
  settings: "Settings",
};

function getUserInitials(name = "") {
  return name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join("") || "MD";
}

function App() {
  const [authPage, setAuthPage] = useState("login");
  const [currentUser, setCurrentUser] = useState(() => {
    const savedUser = localStorage.getItem("medidetect_user");

    try {
      return savedUser ? JSON.parse(savedUser) : null;
    } catch {
      return null;
    }
  });
  const [activePage, setActivePage] = useState("dashboard");
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const handleLogin = (user) => {
    setCurrentUser(user);
    setAuthPage("authenticated");
    setActivePage("dashboard");
  };

  const handleLogout = () => {
    localStorage.removeItem("medidetect_token");
    localStorage.removeItem("medidetect_user");
    setCurrentUser(null);
    setAuthPage("login");
    setActivePage("dashboard");
  };

  if (!currentUser) {
    if (authPage === "register") {
      return (
        <Register
          onRegisterSuccess={() => setAuthPage("login")}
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

  return (
    <div className={`app-shell ${sidebarCollapsed ? "sidebar-collapsed" : ""}`}>
      <aside className={`app-sidebar ${mobileMenuOpen ? "mobile-open" : ""}`}>
        <div className="sidebar-brand-row">
          <button
            type="button"
            className="brand brand-button"
            onClick={() => setActivePage("dashboard")}
            aria-label="MediDetect AI dashboard"
          >
            <span className="brand-mark">
              <HeartPulse size={21} />
            </span>
            <span className="brand-copy">
              <strong>MediDetect AI</strong>
              <small>Healthcare workspace</small>
            </span>
          </button>
          <button
            type="button"
            className="sidebar-collapse-button"
            onClick={() => setSidebarCollapsed((collapsed) => !collapsed)}
            aria-label={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
            title={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            <Menu size={18} />
          </button>
        </div>

        <nav className="navigation" aria-label="Main navigation">
          <span className="sidebar-section-label">WORKSPACE</span>
          {navigation.map(({ id, label, icon: Icon }) => (
            <button
              type="button"
              key={id}
              className={`nav-item ${activePage === id ? "active" : ""}`}
              onClick={() => {
                setActivePage(id);
                setMobileMenuOpen(false);
              }}
              aria-current={activePage === id ? "page" : undefined}
              title={sidebarCollapsed ? label : undefined}
            >
              <Icon size={18} aria-hidden="true" />
              <span>{label}</span>
              {activePage === id && <ChevronRight size={14} className="nav-arrow" />}
            </button>
          ))}
        </nav>

        <nav className="navigation account-navigation" aria-label="Account navigation">
          <span className="sidebar-section-label">ACCOUNT</span>
          {accountNavigation.map(({ id, label, icon: Icon }) => (
            <button
              type="button"
              key={id}
              className={`nav-item ${activePage === id ? "active" : ""}`}
              onClick={() => {
                setActivePage(id);
                setMobileMenuOpen(false);
              }}
              aria-current={activePage === id ? "page" : undefined}
              title={sidebarCollapsed ? label : undefined}
            >
              <Icon size={18} aria-hidden="true" />
              <span>{label}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div className="sidebar-user">
            <span className="user-avatar" aria-hidden="true">
              {getUserInitials(currentUser.full_name)}
            </span>
            <span className="sidebar-user-copy">
              <strong>{currentUser.full_name || "MediDetect user"}</strong>
              <small>{currentUser.email}</small>
            </span>
          </div>
          <button
            type="button"
            className="logout-button"
            onClick={handleLogout}
            aria-label="Log out"
            title={sidebarCollapsed ? "Log out" : undefined}
          >
            <LogOut size={17} />
            <span>Log out</span>
          </button>
        </div>
      </aside>

      {mobileMenuOpen && (
        <button
          type="button"
          className="mobile-sidebar-backdrop"
          onClick={() => setMobileMenuOpen(false)}
          aria-label="Close navigation"
        />
      )}

      <main className="main-content">
        <header className="app-header">
          <div className="app-header-inner">
            <button
              type="button"
              className="mobile-menu-button"
              onClick={() => setMobileMenuOpen(true)}
              aria-label="Open navigation"
            >
              <Menu size={20} />
            </button>
            <div className="workspace-meta">
              <div className="breadcrumb">
                <span>Workspace</span>
                <ChevronRight size={14} aria-hidden="true" />
                <strong>{pageLabels[activePage]}</strong>
              </div>
            </div>
            <div className="app-header-actions">
              <div className="header-status">
                <span className="status-dot" />
                AI System Online
              </div>
              <span className="header-avatar" title={currentUser.email}>
                {getUserInitials(currentUser.full_name)}
              </span>
            </div>
          </div>
        </header>
        {activePage === "dashboard" && (
          <Dashboard
            currentUser={currentUser}
            onSymptom={() => setActivePage("symptom")}
            onXray={() => setActivePage("xray")}
            onHistory={() => setActivePage("history")}
          />
        )}

        {activePage === "symptom" && (
          <SymptomScreening
            onBack={() => setActivePage("dashboard")}
          />
        )}

        {activePage === "xray" && (
          <XRayScreening
            onBack={() => setActivePage("dashboard")}
          />
        )}

        {activePage === "history" && (
          <ScreeningHistory
            onBack={() => setActivePage("dashboard")}
            viewMode="history"
          />
        )}
        {activePage === "patients" && (
          <ScreeningHistory
            onBack={() => setActivePage("dashboard")}
            viewMode="patients"
          />
        )}
        {activePage === "insights" && (
          <AIInsights />
        )}
        {activePage === "reports" && (
          <Reports />
        )}
        {(activePage === "profile" || activePage === "settings") && (
          <AccountPage
            currentUser={currentUser}
            mode={activePage}
            onHistory={() => setActivePage("history")}
            onLogout={handleLogout}
          />
        )}
      </main>
    </div>
  );
}

function Dashboard({ currentUser, onSymptom, onXray, onHistory }) {
  const [overview, setOverview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    let active = true;

    const loadOverview = async () => {
      setLoading(true);
      setError("");

      try {
        const [patientsResponse, symptomsResponse, xrayResponse] =
          await Promise.all([
            api.get("/history/patients", {
              params: { page: 1, limit: 100 },
            }),
            api.get("/history/symptoms", {
              params: { page: 1, limit: 100 },
            }),
            api.get("/history/xray", {
              params: { page: 1, limit: 100 },
            }),
          ]);

        if (active) {
          setOverview({
            patients: patientsResponse.data.patients || [],
            patientCount:
              patientsResponse.data.total_count ??
              patientsResponse.data.count ??
              0,
            symptoms: symptomsResponse.data.screenings || [],
            symptomCount:
              symptomsResponse.data.total_count ??
              symptomsResponse.data.count ??
              0,
            xrays: xrayResponse.data.screenings || [],
            xrayCount:
              xrayResponse.data.total_count ??
              xrayResponse.data.count ??
              0,
          });
        }
      } catch {
        if (active) {
          setError("Dashboard records could not be loaded. Check your connection and try again.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    loadOverview();

    return () => {
      active = false;
    };
  }, [refreshKey]);

  const recentActivity = overview
    ? [
        ...overview.symptoms.map((screening) => ({
          id: `symptom-${screening.id}`,
          type: "Symptom screening",
          detail: screening.disease
            ? `Top-ranked candidate: ${screening.disease}`
            : "Symptom screening record",
          patient: overview.patients.find(
            (patient) => patient.id === screening.patient_id
          )?.name,
          createdAt: screening.created_at,
          icon: Brain,
          color: "blue",
        })),
        ...overview.xrays.map((screening) => ({
          id: `xray-${screening.id}`,
          type: "X-ray screening",
          detail: screening.image_filename || "X-ray screening record",
          patient: overview.patients.find(
            (patient) => patient.id === screening.patient_id
          )?.name,
          createdAt: screening.created_at,
          icon: ScanLine,
          color: "teal",
        })),
      ]
        .sort(
          (first, second) =>
            new Date(second.createdAt || 0) - new Date(first.createdAt || 0)
        )
        .slice(0, 5)
    : [];

  const totalScreenings = overview
    ? overview.symptomCount + overview.xrayCount
    : 0;
  const maxScreeningType = overview
    ? Math.max(overview.symptomCount, overview.xrayCount, 1)
    : 1;

  const formatDate = (date) => {
    if (!date) {
      return "Date unavailable";
    }

    const parsedDate = new Date(date);
    return Number.isNaN(parsedDate.getTime())
      ? "Date unavailable"
      : parsedDate.toLocaleDateString(undefined, {
          month: "short",
          day: "numeric",
        });
  };

  return (
    <div className="page-content dashboard-page">
      <section className="dashboard-hero">
        <div className="dashboard-hero-copy">
          <span className="eyebrow">
            <Activity size={15} aria-hidden="true" />
            YOUR HEALTHCARE WORKSPACE
          </span>
          <h1>
            Welcome back,{" "}
            <span>{currentUser.full_name?.split(/\s+/)[0] || "there"}</span>
          </h1>
          <p>
            Review patient records and start a screening when you are ready.
            MediDetect AI supports clinical workflows; it does not replace a
            qualified healthcare professional.
          </p>
          <div className="hero-actions">
            <button
              type="button"
              className="primary-button"
              onClick={onSymptom}
            >
              <Brain size={17} aria-hidden="true" />
              Start symptom screening
              <ArrowUpRight size={16} aria-hidden="true" />
            </button>
            <button
              type="button"
              className="secondary-button"
              onClick={onXray}
            >
              <ScanLine size={17} aria-hidden="true" />
              X-ray analysis
            </button>
          </div>
          <div className="hero-trust-note">
            <ShieldCheck size={15} aria-hidden="true" />
            Your account's records stay within this protected workspace.
          </div>
        </div>
        <div className="dashboard-hero-art">
          <img
            src={doctorHero}
            alt="Illustration of a doctor with digital healthcare screening cards"
          />
          <div className="hero-image-label">
            <span className="hero-image-icon">
              <HeartPulse size={17} aria-hidden="true" />
            </span>
            <span>
              <strong>Care, made clearer</strong>
              <small>Patient-first screening tools</small>
            </span>
          </div>
        </div>
      </section>

      {error && (
        <div className="dashboard-error" role="alert">
          <span>{error}</span>
          <button
            type="button"
            className="text-button"
            onClick={() => setRefreshKey((key) => key + 1)}
          >
            <RefreshCw size={15} aria-hidden="true" />
            Try again
          </button>
        </div>
      )}

      <section className="dashboard-section">
        <div className="section-heading">
          <div>
            <span className="section-kicker">AT A GLANCE</span>
            <h2>Screening overview</h2>
          </div>
          <button
            type="button"
            className="text-button"
            onClick={() => setRefreshKey((key) => key + 1)}
            disabled={loading}
          >
            <RefreshCw
              size={15}
              className={loading ? "history-spin" : ""}
              aria-hidden="true"
            />
            Refresh data
          </button>
        </div>

        <div className="stat-grid">
          <StatCard
            icon={UsersRound}
            label="Patients on file"
            value={loading || !overview ? "—" : overview.patientCount}
            detail="Your account's patient records"
            color="blue"
          />
          <StatCard
            icon={ClipboardList}
            label="All screenings"
            value={loading || !overview ? "—" : totalScreenings}
            detail="Symptom and X-ray records"
            color="violet"
          />
          <StatCard
            icon={Brain}
            label="Symptom screenings"
            value={loading || !overview ? "—" : overview.symptomCount}
            detail="Stored screening records"
            color="teal"
          />
          <StatCard
            icon={ScanLine}
            label="X-ray screenings"
            value={loading || !overview ? "—" : overview.xrayCount}
            detail="Stored image-screening records"
            color="orange"
          />
        </div>
      </section>

      <div className="dashboard-lower-grid">
        <section className="surface-card activity-chart-card">
          <div className="section-heading compact-heading">
            <div>
              <span className="section-kicker">YOUR RECORDS</span>
              <h2>Screening activity</h2>
            </div>
            <CalendarDays size={20} className="muted-icon" aria-hidden="true" />
          </div>
          <p className="card-description">
            Counts reflect saved records in your account, not model accuracy.
          </p>

          {loading ? (
            <div className="chart-loading" aria-label="Loading screening activity">
              <span />
              <span />
            </div>
          ) : !overview ? (
            <div className="inline-empty">
              Activity is unavailable until your records load.
            </div>
          ) : (
            <div className="activity-bars" aria-label="Screening record counts">
              <ActivityBar
                label="Symptom screenings"
                value={overview.symptomCount}
                max={maxScreeningType}
                color="blue"
              />
              <ActivityBar
                label="X-ray screenings"
                value={overview.xrayCount}
                max={maxScreeningType}
                color="teal"
              />
              <div className="chart-footnote">
                {totalScreenings === 0
                  ? "Your screening activity will appear here after your first saved record."
                  : `${totalScreenings.toLocaleString()} saved screening records`}
              </div>
            </div>
          )}
        </section>

        <section className="surface-card recent-activity-card">
          <div className="section-heading compact-heading">
            <div>
              <span className="section-kicker">LATEST RECORDS</span>
              <h2>Recent activity</h2>
            </div>
            <button
              type="button"
              className="text-button"
              onClick={onHistory}
            >
              View records
              <ChevronRight size={15} aria-hidden="true" />
            </button>
          </div>

          {loading ? (
            <div className="activity-skeleton" aria-label="Loading recent records">
              <span />
              <span />
              <span />
            </div>
          ) : !overview ? (
            <div className="inline-empty">
              Recent activity is unavailable until your records load.
            </div>
          ) : recentActivity.length === 0 ? (
            <div className="inline-empty">
              <span className="empty-icon">
                <ClipboardList size={21} aria-hidden="true" />
              </span>
              <strong>No screening records yet</strong>
              <span>Saved patient screenings will appear here.</span>
            </div>
          ) : (
            <ul className="recent-activity-list">
              {recentActivity.map((item) => {
                const Icon = item.icon;
                return (
                  <li key={item.id}>
                    <span className={`activity-icon ${item.color}`}>
                      <Icon size={17} aria-hidden="true" />
                    </span>
                    <span className="activity-copy">
                      <strong>{item.type}</strong>
                      <small>
                        {item.patient ? `${item.patient} · ` : ""}
                        {item.detail}
                      </small>
                    </span>
                    <time>{formatDate(item.createdAt)}</time>
                  </li>
                );
              })}
            </ul>
          )}
        </section>
      </div>

      <section className="dashboard-section quick-actions-section">
        <div className="section-heading">
          <div>
            <span className="section-kicker">QUICK ACCESS</span>
            <h2>Choose a screening pathway</h2>
          </div>
        </div>
        <div className="quick-action-grid">
          <button
            type="button"
            className="quick-action-card"
            onClick={onSymptom}
          >
            <span className="quick-action-icon blue">
              <Brain size={22} aria-hidden="true" />
            </span>
            <span>
              <strong>Symptom screening</strong>
              <small>Record symptoms and review model rankings.</small>
            </span>
            <ChevronRight size={18} aria-hidden="true" />
          </button>
          <button
            type="button"
            className="quick-action-card"
            onClick={onXray}
          >
            <span className="quick-action-icon teal">
              <ScanLine size={22} aria-hidden="true" />
            </span>
            <span>
              <strong>X-ray analysis</strong>
              <small>Upload an image for the available screening workflow.</small>
            </span>
            <ChevronRight size={18} aria-hidden="true" />
          </button>
          <button
            type="button"
            className="quick-action-card"
            onClick={onHistory}
          >
            <span className="quick-action-icon violet">
              <UsersRound size={22} aria-hidden="true" />
            </span>
            <span>
              <strong>Patients & history</strong>
              <small>Search patient records and review saved screenings.</small>
            </span>
            <ChevronRight size={18} aria-hidden="true" />
          </button>
        </div>
      </section>

      <div className="dashboard-disclaimer">
        <ShieldCheck size={17} aria-hidden="true" />
        <span>
          MediDetect AI provides informational screening support, not a medical
          diagnosis. A low model score cannot rule out a serious condition.
        </span>
      </div>
    </div>
  );
}

function StatCard({ icon: Icon, label, value, detail, color }) {
  return (
    <article className={`stat-card ${color}`}>
      <div className="stat-card-top">
        <span className={`stat-icon ${color}`}>
          <Icon size={20} aria-hidden="true" />
        </span>
        <span className="stat-card-label">{label}</span>
      </div>
      <strong className="stat-card-value">{value}</strong>
      <span className="stat-card-detail">{detail}</span>
    </article>
  );
}

function ActivityBar({ label, value, max, color }) {
  const width = value === 0 ? 0 : Math.max((value / max) * 100, 4);

  return (
    <div className="activity-bar-row">
      <div className="activity-bar-label">
        <span>{label}</span>
        <strong>{value.toLocaleString()}</strong>
      </div>
      <div
        className="activity-bar-track"
        role="img"
        aria-label={`${label}: ${value}`}
      >
        <span
          className={`activity-bar-fill ${color}`}
          style={{ width: `${width}%` }}
        />
      </div>
    </div>
  );
}

function AIInsights() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [insights, setInsights] = useState(null);

  useEffect(() => {
    let active = true;

    Promise.all([
      api.get("/history/patients", { params: { page: 1, limit: 100 } }),
      api.get("/history/symptoms", { params: { page: 1, limit: 100 } }),
      api.get("/history/xray", { params: { page: 1, limit: 100 } }),
    ])
      .then(([patientsResponse, symptomsResponse, xrayResponse]) => {
        if (!active) return;

        const symptoms =
          symptomsResponse.data.screenings || [];
        const distribution = symptoms.reduce((counts, screening) => {
          const disease = screening.disease || "Unspecified";
          counts[disease] = (counts[disease] || 0) + 1;
          return counts;
        }, {});

        setInsights({
          patientCount:
            patientsResponse.data.total_count ??
            patientsResponse.data.count ??
            0,
          symptomCount:
            symptomsResponse.data.total_count ??
            symptomsResponse.data.count ??
            0,
          xrayCount:
            xrayResponse.data.total_count ??
            xrayResponse.data.count ??
            0,
          distribution,
        });
      })
      .catch(() => {
        if (active) {
          setError("AI insights could not be loaded from saved records.");
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const diseaseRows = insights
    ? Object.entries(insights.distribution)
        .sort((left, right) => right[1] - left[1])
        .slice(0, 8)
    : [];

  return (
    <div className="page-content account-page">
      <section className="module-header">
        <div className="module-icon cyan">
          <BarChart3 size={28} />
        </div>
        <div>
          <span>REAL ACCOUNT DATA</span>
          <h3>AI Insights</h3>
          <p>Saved screening trends derived only from your patient records.</p>
        </div>
      </section>

      {error && <div className="dashboard-error" role="alert">{error}</div>}

      <div className="stat-grid">
        <StatCard icon={UsersRound} label="Patients" value={loading ? "—" : insights?.patientCount ?? 0} detail="Account records" color="blue" />
        <StatCard icon={Brain} label="Symptom screenings" value={loading ? "—" : insights?.symptomCount ?? 0} detail="Saved symptom records" color="teal" />
        <StatCard icon={ScanLine} label="X-ray screenings" value={loading ? "—" : insights?.xrayCount ?? 0} detail="Saved X-ray records" color="orange" />
        <StatCard icon={ClipboardList} label="Disease labels" value={loading ? "—" : diseaseRows.length} detail="Unique saved top candidates" color="violet" />
      </div>

      <section className="surface-card insights-distribution">
        <div className="section-heading">
          <div>
            <span className="section-kicker">TOP-RANKED CANDIDATES</span>
            <h2>Saved screening distribution</h2>
          </div>
        </div>
        {loading ? (
          <div className="activity-skeleton"><span /><span /><span /></div>
        ) : diseaseRows.length === 0 ? (
          <div className="inline-empty">No symptom records are available yet.</div>
        ) : (
          <div className="activity-bars">
            {diseaseRows.map(([disease, count]) => (
              <ActivityBar
                key={disease}
                label={disease}
                value={count}
                max={diseaseRows[0][1]}
                color="blue"
              />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

function Reports() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [summary, setSummary] = useState(null);

  useEffect(() => {
    let active = true;

    Promise.all([
      api.get("/history/patients", { params: { page: 1, limit: 100 } }),
      api.get("/history/symptoms", { params: { page: 1, limit: 100 } }),
      api.get("/history/xray", { params: { page: 1, limit: 100 } }),
    ])
      .then(([patientsResponse, symptomsResponse, xrayResponse]) => {
        if (!active) return;
        setSummary({
          patients:
            patientsResponse.data.total_count ??
            patientsResponse.data.count ??
            0,
          symptoms:
            symptomsResponse.data.total_count ??
            symptomsResponse.data.count ??
            0,
          xrays:
            xrayResponse.data.total_count ??
            xrayResponse.data.count ??
            0,
        });
      })
      .catch(() => {
        if (active) setError("Report summary could not be loaded.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="page-content account-page">
      <section className="module-header report-header">
        <div className="module-icon cyan">
          <FileText size={28} />
        </div>
        <div>
          <span>SAVED RECORDS</span>
          <h3>Reports</h3>
          <p>Review report counts and print a summary of records in this account.</p>
        </div>
        <button
          type="button"
          className="primary-button"
          onClick={() => window.print()}
        >
          <FileText size={17} />
          Print summary
        </button>
      </section>

      {error && <div className="dashboard-error" role="alert">{error}</div>}

      <div className="stat-grid">
        <StatCard icon={UsersRound} label="Patient report" value={loading ? "—" : summary?.patients ?? 0} detail="Saved patients" color="blue" />
        <StatCard icon={Brain} label="Symptom report" value={loading ? "—" : summary?.symptoms ?? 0} detail="Saved symptom screenings" color="teal" />
        <StatCard icon={ScanLine} label="X-ray report" value={loading ? "—" : summary?.xrays ?? 0} detail="Saved X-ray screenings" color="orange" />
      </div>
    </div>
  );
}

function AccountPage({ currentUser, mode, onHistory, onLogout }) {
  const isProfile = mode === "profile";

  return (
    <div className="page-content account-page">
      <section className="module-header">
        <div className="module-icon cyan">
          {isProfile ? <UserRound size={28} /> : <Settings size={28} />}
        </div>
        <div>
          <span>ACCOUNT</span>
          <h3>{isProfile ? "Profile" : "Settings"}</h3>
          <p>
            {isProfile
              ? "Review the account information used for this workspace."
              : "Workspace preferences and account controls."}
          </p>
        </div>
      </section>

      <section className="surface-card account-details-card">
        <div className="account-details-grid">
          <div>
            <span>Full name</span>
            <strong>{currentUser.full_name || "Not available"}</strong>
          </div>
          <div>
            <span>Email address</span>
            <strong>{currentUser.email}</strong>
          </div>
          <div>
            <span>Account status</span>
            <strong className="status-label">Signed in</strong>
          </div>
        </div>
        <div className="account-actions">
          <button type="button" className="secondary-button" onClick={onHistory}>
            <ClipboardList size={17} />
            View screening history
          </button>
          <button type="button" className="secondary-button logout-action" onClick={onLogout}>
            <LogOut size={17} />
            Log out
          </button>
        </div>
      </section>
    </div>
  );
}

export default App;
