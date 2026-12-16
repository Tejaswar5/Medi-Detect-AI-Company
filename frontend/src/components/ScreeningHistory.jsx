import { useEffect, useState } from "react";
import {
  Activity,
  Brain,
  CalendarDays,
  ChevronLeft,
  ChevronRight,
  Search,
  RefreshCw,
  ScanLine,
  ShieldCheck,
  UserRound,
} from "lucide-react";

import api from "../api";

const PAGE_SIZE = 20;

function ScreeningHistory({ onBack, viewMode = "all" }) {

  const [patients, setPatients] = useState([]);
  const [symptomScreenings, setSymptomScreenings] = useState([]);
  const [xrayScreenings, setXrayScreenings] = useState([]);
  const [totalCounts, setTotalCounts] = useState({
    patients: 0,
    symptoms: 0,
    xrays: 0,
  });
  const [page, setPage] = useState(1);
  const [patientSearch, setPatientSearch] = useState("");
  const [bloodGroupFilter, setBloodGroupFilter] = useState("");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");


  // ============================================================
  // LOAD HISTORY
  // ============================================================

  const fetchHistory = async (targetPage) => {
    const [
      patientsResponse,
      symptomsResponse,
      xrayResponse,
    ] = await Promise.all([
      api.get("/history/patients", {
        params: { page: targetPage, limit: PAGE_SIZE },
      }),
      api.get("/history/symptoms", {
        params: { page: targetPage, limit: PAGE_SIZE },
      }),
      api.get("/history/xray", {
        params: { page: targetPage, limit: PAGE_SIZE },
      }),
    ]);

    return {
      patients: patientsResponse.data,
      symptoms: symptomsResponse.data,
      xray: xrayResponse.data,
    };
  };

  const applyHistory = (history) => {
    setPatients(history.patients.patients || []);
    setSymptomScreenings(history.symptoms.screenings || []);
    setXrayScreenings(history.xray.screenings || []);
    setTotalCounts({
      patients:
        history.patients.total_count ?? history.patients.count ?? 0,
      symptoms:
        history.symptoms.total_count ?? history.symptoms.count ?? 0,
      xrays:
        history.xray.total_count ?? history.xray.count ?? 0,
    });
  };

  const loadHistory = async (targetPage = page) => {
    try {
      setLoading(true);
      setError("");
      applyHistory(await fetchHistory(targetPage));
    } catch {
      setError("Unable to load screening history. Make sure the backend is running.");
    } finally {
      setLoading(false);
    }
  };

  const changePage = (targetPage) => {
    setLoading(true);
    setError("");
    setPage(targetPage);
  };

  useEffect(() => {
    let cancelled = false;

    fetchHistory(page)
      .then((history) => {
        if (!cancelled) {
          applyHistory(history);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setError("Unable to load screening history. Make sure the backend is running.");
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [page]);

  const filteredPatients = patients.filter((patient) => {
    const query = patientSearch.trim().toLowerCase();
    const matchesSearch =
    !query ||
    [patient.name, patient.email_id, patient.phone]
      .filter(Boolean)
      .some((value) => value.toLowerCase().includes(query));
    const matchesBloodGroup =
    !bloodGroupFilter || patient.blood_group === bloodGroupFilter;
    return matchesSearch && matchesBloodGroup;
  });
  const maxRecordCount = Math.max(
    totalCounts.patients,
    totalCounts.symptoms,
    totalCounts.xrays
  );
  const totalPages = Math.max(1, Math.ceil(maxRecordCount / PAGE_SIZE));
  const hasNextPage = page < totalPages;

  // ============================================================
  // FORMAT DATE
  // ============================================================

  const formatDate = (date) => {

    if (!date) {
      return "—";
    }

    return new Date(date).toLocaleString();

  };


  // ============================================================
  // FORMAT CONFIDENCE
  // ============================================================

  const formatModelScore = (score) => {

    if (
      score === null ||
      score === undefined
    ) {

      return "—";

    }

    return Number(score).toFixed(4);

  };


  // ============================================================
  // RENDER
  // ============================================================

  return (

    <div className="page-content">


      {/* ======================================================
          HEADER
      ====================================================== */}

      <section className="module-header">

        <div className="module-icon cyan">

          <Activity size={28} />

        </div>


        <div>

          <span>
            {viewMode === "patients"
              ? "PATIENT MANAGEMENT"
              : viewMode === "history"
                ? "SCREENING RECORDS"
                : "SCREENING RECORDS"}
          </span>

          <h3>
            {viewMode === "patients"
              ? "Patient Management"
              : "Screening History"}
          </h3>

          <p>
            View previous patient screening records
            retrieved from the MediDetect AI database.
          </p>

        </div>

      </section>


      {/* ======================================================
          ACTIONS
      ====================================================== */}

      <div className="history-actions">

        <button
          className="secondary-button"
          onClick={onBack}
        >
          Back to Dashboard
        </button>


        <button
          className="secondary-button"
          onClick={() => loadHistory(page)}
          disabled={loading}
        >

          <RefreshCw
            size={17}
            className={
              loading
                ? "history-spin"
                : ""
            }
          />

          Refresh

        </button>
        <div className="history-pagination" aria-label="Patient and screening pages">
          <button
            type="button"
            className="pagination-button"
            onClick={() => changePage(Math.max(1, page - 1))}
            disabled={loading || page === 1}
            aria-label="Previous page"
          >
            <ChevronLeft size={17} aria-hidden="true" />
          </button>
          <span>
            Page <strong>{page}</strong> of {totalPages}
          </span>
          <button
            type="button"
            className="pagination-button"
            onClick={() => changePage(page + 1)}
            disabled={loading || !hasNextPage}
            aria-label="Next page"
          >
            <ChevronRight size={17} aria-hidden="true" />
          </button>
        </div>
      </div>


      {/* ======================================================
          ERROR
      ====================================================== */}

      {error && (

        <div className="history-error">

          <ShieldCheck size={18} />

          <span>{error}</span>

        </div>

      )}


      {/* ======================================================
          LOADING
      ====================================================== */}

      {loading ? (

        <div className="history-loading">

          <RefreshCw
            size={30}
            className="history-spin"
          />

          <p>
            Loading screening history...
          </p>

        </div>

      ) : (

        <>


          {/* ==================================================
              SUMMARY CARDS
          ================================================== */}
          {(viewMode === "all" || viewMode === "patients") && (

          <section className="history-summary-grid">


            <div className="history-summary-card">

              <div className="history-summary-icon cyan">

                <UserRound size={21} />

              </div>

              <div>

                <span>Total Patients</span>

                <strong>
                  {totalCounts.patients}
                </strong>

              </div>

            </div>


            <div className="history-summary-card">

              <div className="history-summary-icon cyan">

                <Brain size={21} />

              </div>

              <div>

                <span>Symptom Screenings</span>

                <strong>
                  {totalCounts.symptoms}
                </strong>

              </div>

            </div>


            <div className="history-summary-card">

              <div className="history-summary-icon emerald">

                <ScanLine size={21} />

              </div>

              <div>

                <span>X-Ray Screenings</span>

                <strong>
                  {totalCounts.xrays}
                </strong>

              </div>

            </div>


          </section>
          )}


          {/* ==================================================
              PATIENT HISTORY
          ================================================== */}
          {(viewMode === "all" || viewMode === "patients") && (

          <section className="history-section">

            <div className="history-section-heading">

              <div>

                <span>PATIENT RECORDS</span>

                <h3>Patients</h3>

              </div>

              <span className="history-count">

                {totalCounts.patients} records

              </span>

            </div>

            <div className="patient-tools">
              <label className="patient-search">
                <Search size={17} aria-hidden="true" />
                <input
                  type="search"
                  value={patientSearch}
                  onChange={(event) => setPatientSearch(event.target.value)}
                  placeholder="Search this page by name, phone or email"
                  aria-label="Search patients on this page"
                />
              </label>
              <label className="patient-filter">
                <span>Blood group</span>
                <select
                  value={bloodGroupFilter}
                  onChange={(event) => setBloodGroupFilter(event.target.value)}
                  aria-label="Filter patients by blood group"
                >
                  <option value="">All groups</option>
                  {["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"].map(
                    (group) => (
                      <option key={group} value={group}>
                        {group}
                      </option>
                    )
                  )}
                </select>
              </label>
            </div>


            <div className="history-table-wrapper">

              {filteredPatients.length === 0 ? (

                <div className="history-empty">

                  {patients.length === 0
                    ? "No patient records found."
                    : "No patients match the current search and filter."}

                </div>

              ) : (

                <table className="history-table">

                  <thead>

                    <tr>

                      <th>ID</th>

                      <th>Patient</th>

                      <th>Contact</th>

                      <th>Age</th>

                      <th>Gender</th>

                      <th>Blood Group</th>

                      <th>Created</th>

                    </tr>

                  </thead>


                  <tbody>

                    {filteredPatients.map(
                      (patient) => (

                        <tr
                          key={patient.id}
                        >

                          <td>
                            #{patient.id}
                          </td>

                          <td>

                            <div className="history-patient">

                              <div className="history-avatar">

                                <UserRound
                                  size={16}
                                />

                              </div>

                              <strong>
                                {patient.name}
                              </strong>

                            </div>

                          </td>

                          <td>

                            <div>

                              <div>
                                {patient.phone}
                              </div>

                              <small>
                                {patient.email_id}
                              </small>

                            </div>

                          </td>

                          <td>
                            {patient.age}
                          </td>

                          <td>
                            {patient.gender}
                          </td>

                          <td>

                            <span className="blood-badge">

                              {patient.blood_group}

                            </span>

                          </td>

                          <td>
                            {formatDate(
                              patient.created_at
                            )}
                          </td>

                        </tr>

                      )
                    )}

                  </tbody>

                </table>

              )}

            </div>

          </section>
          )}


          {/* ==================================================
              SYMPTOM SCREENING HISTORY
          ================================================== */}
          {(viewMode === "all" || viewMode === "history") && (

          <section className="history-section">

            <div className="history-section-heading">

              <div>

                <span>NLP + MACHINE LEARNING</span>

                <h3>Symptom Screenings</h3>

              </div>

              <span className="history-count">

                {totalCounts.symptoms} records

              </span>

            </div>


            <div className="history-table-wrapper">

              {symptomScreenings.length === 0 ? (

                <div className="history-empty">

                  No symptom screenings found.

                </div>

              ) : (

                <table className="history-table">

                  <thead>

                    <tr>

                      <th>ID</th>

                      <th>Patient ID</th>

                      <th>Symptoms</th>

                      <th>Top-ranked model candidate</th>

                      <th>Uncalibrated model score</th>

                      <th>Stage</th>

                      <th>Created</th>

                    </tr>

                  </thead>


                  <tbody>

                    {symptomScreenings.map(
                      (screening) => (

                        <tr
                          key={screening.id}
                        >

                          <td>
                            #{screening.id}
                          </td>

                          <td>

                            <span className="patient-id-badge">

                              #{screening.patient_id}

                            </span>

                          </td>

                          <td>

                            <div className="symptom-list">

                              {(screening.symptoms || [])
                                .slice(0, 3)
                                .map(
                                  (
                                    symptom,
                                    index
                                  ) => (

                                    <span
                                      key={index}
                                    >

                                      {symptom}

                                    </span>

                                  )
                                )}

                              {(
                                screening.symptoms ||
                                []
                              ).length > 3 && (

                                <small>

                                  +
                                  {screening.symptoms.length - 3}
                                  {" more"}

                                </small>

                              )}

                            </div>

                          </td>

                          <td>

                            <strong>

                              {screening.disease}

                            </strong>

                            <small className="history-subtext">

                              {screening.organ_affected}
                              {" • "}
                              {screening.system}

                            </small>

                          </td>

                          <td>

                            <span className="confidence-badge">

                              {formatModelScore(
                                screening.confidence
                              )}

                            </span>

                          </td>

                          <td>

                            <span className="stage-badge">

                              {screening.stage}

                            </span>

                          </td>

                          <td>

                            <div className="history-date">

                              <CalendarDays
                                size={15}
                              />

                              {formatDate(
                                screening.created_at
                              )}

                            </div>

                          </td>

                        </tr>

                      )
                    )}

                  </tbody>

                </table>

              )}

            </div>

          </section>
          )}


          {/* ==================================================
              X-RAY SCREENING HISTORY
          ================================================== */}
          {(viewMode === "all" || viewMode === "history") && (

          <section className="history-section">

            <div className="history-section-heading">

              <div>

                <span>COMPUTER VISION</span>

                <h3>X-Ray Screenings</h3>

              </div>

              <span className="history-count">

                {totalCounts.xrays} records

              </span>

            </div>


            <div className="history-table-wrapper">

              {xrayScreenings.length === 0 ? (

                <div className="history-empty">

                  No X-ray screenings found.

                </div>

              ) : (

                <table className="history-table">

                  <thead>

                    <tr>

                      <th>ID</th>

                      <th>Patient ID</th>

                      <th>Image</th>

                      <th>Model prediction (unverified)</th>

                      <th>Uncalibrated model score</th>

                      <th>Created</th>

                    </tr>

                  </thead>


                  <tbody>

                    {xrayScreenings.map(
                      (screening) => (

                        <tr
                          key={screening.id}
                        >

                          <td>
                            #{screening.id}
                          </td>

                          <td>

                            <span className="patient-id-badge">

                              #{screening.patient_id}

                            </span>

                          </td>

                          <td>

                            <div className="xray-history-file">

                              <ScanLine
                                size={16}
                              />

                              <span>

                                {screening.image_filename}

                              </span>

                            </div>

                          </td>

                          <td>

                            <strong>

                              {screening.disease}

                            </strong>

                          </td>

                          <td>

                            <span className="confidence-badge">

                              {formatModelScore(
                                screening.confidence
                              )}

                            </span>

                          </td>

                          <td>

                            <div className="history-date">

                              <CalendarDays
                                size={15}
                              />

                              {formatDate(
                                screening.created_at
                              )}

                            </div>

                          </td>

                        </tr>

                      )
                    )}

                  </tbody>

                </table>

              )}

            </div>

          </section>
          )}


          {/* ==================================================
              DISCLAIMER
          ================================================== */}

          <div className="disclaimer">

            <ShieldCheck size={16} />

            <span>

              MediDetect AI provides AI-based screening
              information for educational and informational
              purposes only. Screening records do not
              constitute a medical diagnosis or substitute
              for professional medical care.

            </span>

          </div>


        </>

      )}

    </div>

  );

}


export default ScreeningHistory;