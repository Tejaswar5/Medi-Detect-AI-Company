import { useEffect, useState } from "react";
import {
  Activity,
  Brain,
  CalendarDays,
  RefreshCw,
  ScanLine,
  ShieldCheck,
  UserRound,
} from "lucide-react";

import "../App.css";
import api from "../api";


function ScreeningHistory({ onBack }) {

  const [patients, setPatients] = useState([]);
  const [symptomScreenings, setSymptomScreenings] = useState([]);
  const [xrayScreenings, setXrayScreenings] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");


  // ============================================================
  // LOAD HISTORY
  // ============================================================

  const loadHistory = async () => {

    try {

      setLoading(true);
      setError("");


      const [
        patientsResponse,
        symptomsResponse,
        xrayResponse,
      ] = await Promise.all([
        api.get("/history/patients"),
        api.get("/history/symptoms"),
        api.get("/history/xray"),
      ]);
      
      const patientsData = patientsResponse.data;
      const symptomsData = symptomsResponse.data;
      const xrayData = xrayResponse.data;

      setPatients(
        patientsData.patients || []
      );

      setSymptomScreenings(
        symptomsData.screenings || []
      );

      setXrayScreenings(
        xrayData.screenings || []
      );


    } catch (error) {

      console.error(
        "History loading error:",
        error
      );

      setError(
        "Unable to load screening history. Make sure the backend is running."
      );

    } finally {

      setLoading(false);

    }

  };


  // ============================================================
  // LOAD ON PAGE OPEN
  // ============================================================

  useEffect(() => {

    loadHistory();

  }, []);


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

  const formatConfidence = (confidence) => {

    if (
      confidence === null ||
      confidence === undefined
    ) {

      return "—";

    }

    return `${(confidence * 100).toFixed(2)}%`;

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

          <span>SCREENING RECORDS</span>

          <h3>Screening History</h3>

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
          onClick={loadHistory}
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

          <section className="history-summary-grid">


            <div className="history-summary-card">

              <div className="history-summary-icon cyan">

                <UserRound size={21} />

              </div>

              <div>

                <span>Total Patients</span>

                <strong>
                  {patients.length}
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
                  {symptomScreenings.length}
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
                  {xrayScreenings.length}
                </strong>

              </div>

            </div>


          </section>


          {/* ==================================================
              PATIENT HISTORY
          ================================================== */}

          <section className="history-section">

            <div className="history-section-heading">

              <div>

                <span>PATIENT RECORDS</span>

                <h3>Patients</h3>

              </div>

              <span className="history-count">

                {patients.length} records

              </span>

            </div>


            <div className="history-table-wrapper">

              {patients.length === 0 ? (

                <div className="history-empty">

                  No patient records found.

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

                    {patients.map(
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


          {/* ==================================================
              SYMPTOM SCREENING HISTORY
          ================================================== */}

          <section className="history-section">

            <div className="history-section-heading">

              <div>

                <span>NLP + MACHINE LEARNING</span>

                <h3>Symptom Screenings</h3>

              </div>

              <span className="history-count">

                {symptomScreenings.length} records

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

                      <th>Possible Condition</th>

                      <th>Confidence</th>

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

                              {formatConfidence(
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


          {/* ==================================================
              X-RAY SCREENING HISTORY
          ================================================== */}

          <section className="history-section">

            <div className="history-section-heading">

              <div>

                <span>COMPUTER VISION</span>

                <h3>X-Ray Screenings</h3>

              </div>

              <span className="history-count">

                {xrayScreenings.length} records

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

                      <th>Possible Condition</th>

                      <th>Confidence</th>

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

                              {formatConfidence(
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