import { useState } from "react";
import api from "../api";
import {
  Activity,
  Brain,
  ChevronRight,
  Mail,
  Phone,
  UserRound,
  AlertCircle,
  CheckCircle2,
  Loader2,
} from "lucide-react";

function SymptomScreening({ onBack }) {
  const [formData, setFormData] = useState({
    patient_name: "",
    phone: "",
    email_id: "",
    blood_group: "",
    age: "",
    gender: "",
    symptoms: "",
  });

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleChange = (event) => {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    setError("");
    setResult(null);

    // Patient name validation
    if (!formData.patient_name.trim()) {
      setError("Please enter the patient name.");
      return;
    }

    // Phone validation
    if (!formData.phone.trim()) {
      setError("Please enter the phone number.");
      return;
    }

    // Email validation
    if (!formData.email_id.trim()) {
      setError("Please enter the email address.");
      return;
    }

    // Blood group validation
    if (!formData.blood_group) {
      setError("Please select the blood group.");
      return;
    }

    // Age validation
    if (!formData.age) {
      setError("Please enter the age.");
      return;
    }

    if (
      Number(formData.age) < 1 ||
      Number(formData.age) > 120
    ) {
      setError("Please enter a valid age between 1 and 120.");
      return;
    }

    // Gender validation
    if (!formData.gender) {
      setError("Please select the gender.");
      return;
    }

    // Symptoms validation
    if (!formData.symptoms.trim()) {
      setError("Please enter at least one symptom.");
      return;
    }

    // Support both comma and semicolon separated symptoms
    const symptoms = formData.symptoms
      .split(/[,;]+/)
      .map((symptom) => symptom.trim())
      .filter(Boolean);

    if (symptoms.length === 0) {
      setError("Please enter valid symptoms.");
      return;
    }

    const screeningData = {
      patient_name: formData.patient_name.trim(),
      phone: formData.phone.trim(),
      email_id: formData.email_id.trim(),
      blood_group: formData.blood_group,
      age: Number(formData.age),
      gender: formData.gender,
      symptoms: symptoms,
    };

    try {
      setLoading(true);

      console.log(
        "Sending symptom screening request:",
        screeningData
      );

      const response = await api.post(
        "/symptom/predict",
        screeningData
      );

      console.log(
        "Symptom prediction response:",
        response.data
      );

      setResult(response.data);

    } catch (err) {
      console.error(
        "Symptom prediction error:",
        err
      );

      if (err.response) {
        setError(
          err.response.data?.detail ||
            "The backend could not process the screening request."
        );
      } else if (err.request) {
        setError(
          "Unable to connect to the MediDetect AI backend. Please make sure FastAPI is running."
        );
      } else {
        setError(
          "Something went wrong while processing the screening."
        );
      }
    } finally {
      setLoading(false);
    }
  };

  const handleNewScreening = () => {
    setResult(null);
    setError("");
  };

  return (
    <div className="page-content">

      {/* ==================================================
          MODULE HEADER
      ================================================== */}
      <section className="module-header">
        <div className="module-icon cyan">
          <Brain size={28} />
        </div>

        <div>
          <span>AI SCREENING MODULE</span>

          <h3>Symptom-Based Screening</h3>

          <p>
            Enter patient information and reported
            symptoms for AI-based screening.
          </p>
        </div>
      </section>

      {!result ? (
        <form
          className="screening-form"
          onSubmit={handleSubmit}
        >

          {/* ==================================================
              PATIENT INFORMATION
          ================================================== */}
          <section className="form-card">

            <div className="form-card-header">

              <div className="form-section-icon cyan">
                <UserRound size={18} />
              </div>

              <div>
                <h3>Patient Information</h3>

                <p>
                  Enter the patient's basic information.
                </p>
              </div>

            </div>

            <div className="form-grid">

              {/* Patient Name */}
              <div className="form-field">

                <label htmlFor="patient_name">
                  Patient Name
                </label>

                <input
                  id="patient_name"
                  name="patient_name"
                  type="text"
                  placeholder="Enter patient name"
                  value={formData.patient_name}
                  onChange={handleChange}
                  disabled={loading}
                />

              </div>

              {/* Phone */}
              <div className="form-field">

                <label htmlFor="phone">
                  Phone Number
                </label>

                <div className="input-with-icon">

                  <Phone size={16} />

                  <input
                    id="phone"
                    name="phone"
                    type="tel"
                    placeholder="Enter phone number"
                    value={formData.phone}
                    onChange={handleChange}
                    disabled={loading}
                  />

                </div>

              </div>

              {/* Email */}
              <div className="form-field">

                <label htmlFor="email_id">
                  Email Address
                </label>

                <div className="input-with-icon">

                  <Mail size={16} />

                  <input
                    id="email_id"
                    name="email_id"
                    type="email"
                    placeholder="Enter email address"
                    value={formData.email_id}
                    onChange={handleChange}
                    disabled={loading}
                  />

                </div>

              </div>

              {/* Blood Group */}
              <div className="form-field">

                <label htmlFor="blood_group">
                  Blood Group
                </label>

                <select
                  id="blood_group"
                  name="blood_group"
                  value={formData.blood_group}
                  onChange={handleChange}
                  disabled={loading}
                >

                  <option value="">
                    Select blood group
                  </option>

                  <option value="A+">A+</option>
                  <option value="A-">A-</option>
                  <option value="B+">B+</option>
                  <option value="B-">B-</option>
                  <option value="AB+">AB+</option>
                  <option value="AB-">AB-</option>
                  <option value="O+">O+</option>
                  <option value="O-">O-</option>

                </select>

              </div>

              {/* Age */}
              <div className="form-field">

                <label htmlFor="age">
                  Age
                </label>

                <input
                  id="age"
                  name="age"
                  type="number"
                  min="1"
                  max="120"
                  placeholder="Enter age"
                  value={formData.age}
                  onChange={handleChange}
                  disabled={loading}
                />

              </div>

              {/* Gender */}
              <div className="form-field">

                <label htmlFor="gender">
                  Gender
                </label>

                <select
                  id="gender"
                  name="gender"
                  value={formData.gender}
                  onChange={handleChange}
                  disabled={loading}
                >

                  <option value="">
                    Select gender
                  </option>

                  <option value="Male">
                    Male
                  </option>

                  <option value="Female">
                    Female
                  </option>

                  <option value="Other">
                    Other
                  </option>

                </select>

              </div>

            </div>

          </section>


          {/* ==================================================
              REPORTED SYMPTOMS
          ================================================== */}
          <section className="form-card">

            <div className="form-card-header">

              <div className="form-section-icon emerald">
                <Activity size={18} />
              </div>

              <div>
                <h3>Reported Symptoms</h3>

                <p>
                  Manually enter the symptoms reported by
                  the patient.
                </p>
              </div>

            </div>

            <div className="form-field">

              <label htmlFor="symptoms">
                Enter Symptoms
              </label>

              <textarea
                id="symptoms"
                name="symptoms"
                rows="6"
                placeholder="Example: fatigue, weakness, dizziness, headache..."
                value={formData.symptoms}
                onChange={handleChange}
                disabled={loading}
              />

            </div>

            <div className="symptom-input-hint">
              Enter all currently reported symptoms.
              Separate multiple symptoms using commas or
              semicolons.
            </div>

          </section>


          {/* ==================================================
              ERROR
          ================================================== */}
          {error && (
            <div className="form-error">
              <AlertCircle size={16} />
              <span>{error}</span>
            </div>
          )}


          {/* ==================================================
              ACTIONS
          ================================================== */}
          <div className="form-actions">

            <button
              type="button"
              className="secondary-button"
              onClick={onBack}
              disabled={loading}
            >
              Back to Dashboard
            </button>

            <button
              type="submit"
              className="primary-button"
              disabled={loading}
            >

              {loading ? (
                <>
                  <Loader2
                    size={17}
                    className="loading-spinner"
                  />

                  Analyzing...

                </>
              ) : (
                <>
                  <Brain size={17} />

                  Analyze Symptoms

                  <ChevronRight size={17} />
                </>
              )}

            </button>

          </div>


          {/* ==================================================
              DISCLAIMER
          ================================================== */}
          <div className="form-disclaimer">

            <span>
              AI screening output is informational only
              and does not constitute a medical diagnosis.
            </span>

          </div>

        </form>
      ) : (

        /* ==================================================
           RESULT
        ================================================== */
        <section className="screening-result">

          <div className="result-success">
            <CheckCircle2 size={22} />

            <div>
              <h3>
                AI Screening Completed
              </h3>

              <p>
                The symptom screening analysis has been
                completed successfully.
              </p>
            </div>
          </div>


          {/* Patient */}
          <div className="result-card">

            <div className="result-card-header">
              <UserRound size={18} />

              <div>
                <h3>
                  Patient Information
                </h3>

                <p>
                  Submitted screening information
                </p>
              </div>
            </div>

            <div className="result-patient-grid">

              <div>
                <span>Name</span>
                <strong>
                  {result.patient.name}
                </strong>
              </div>

              <div>
                <span>Age</span>
                <strong>
                  {result.patient.age}
                </strong>
              </div>

              <div>
                <span>Gender</span>
                <strong>
                  {result.patient.gender}
                </strong>
              </div>

              <div>
                <span>Blood Group</span>
                <strong>
                  {result.patient.blood_group}
                </strong>
              </div>

            </div>

          </div>


          {/* Prediction */}
          <div className="result-card prediction-card">

            <div className="result-card-header">
              <Brain size={18} />

              <div>
                <h3>
                  AI Screening Result
                </h3>

                <p>
                  Machine-learning screening output
                </p>
              </div>
            </div>

            <div className="prediction-main">

              <div className="prediction-disease">

                <span>
                  Possible Condition
                </span>

                <h2>
                  {result.prediction.disease}
                </h2>

              </div>

              <div className="prediction-confidence">

                <span>
                  Model Confidence
                </span>

                <strong>
                  {(
                    result.prediction.confidence * 100
                  ).toFixed(2)}
                  %
                </strong>

              </div>

            </div>

            <div className="prediction-details">

              <div>
                <span>Organ</span>
                <strong>
                  {result.prediction.organ_affected}
                </strong>
              </div>

              <div>
                <span>System</span>
                <strong>
                  {result.prediction.system}
                </strong>
              </div>

              <div>
                <span>Assessment</span>
                <strong>
                  {result.prediction.stage}
                </strong>
              </div>

              <div>
                <span>Recommended Tests</span>
                <strong>
                  {result.prediction.recommended_tests}
                </strong>
              </div>

            </div>

          </div>


          {/* AI Recommendations */}
          <div className="result-card">

            <div className="result-card-header">

              <div className="form-section-icon emerald">
                <Activity size={18} />
              </div>

              <div>
                <h3>
                  AI General Recommendations
                </h3>

                <p>
                  General informational guidance generated
                  from the screening result.
                </p>
              </div>

            </div>


            {/* Food */}
            <div className="recommendation-section">

              <h4>
                Food & Nutrition
              </h4>

              <ul>
                {result.ai_recommendations
                  .food_recommendations
                  .map((item, index) => (
                    <li key={index}>
                      {item}
                    </li>
                  ))}
              </ul>

            </div>


            {/* Precautions */}
            <div className="recommendation-section">

              <h4>
                Precautions
              </h4>

              <ul>
                {result.ai_recommendations
                  .precautions
                  .map((item, index) => (
                    <li key={index}>
                      {item}
                    </li>
                  ))}
              </ul>

            </div>


            {/* General Guidance */}
            <div className="recommendation-section">

              <h4>
                General Guidance
              </h4>

              <ul>
                {result.ai_recommendations
                  .general_guidance
                  .map((item, index) => (
                    <li key={index}>
                      {item}
                    </li>
                  ))}
              </ul>

            </div>


            {/* Medical Help */}
            <div className="recommendation-section">

              <h4>
                When to Seek Medical Help
              </h4>

              <ul>
                {result.ai_recommendations
                  .when_to_seek_medical_help
                  .map((item, index) => (
                    <li key={index}>
                      {item}
                    </li>
                  ))}
              </ul>

            </div>

          </div>


          {/* Disclaimer */}
          <div className="result-disclaimer">
            <AlertCircle size={17} />

            <span>
              {result.disclaimer}
            </span>
          </div>


          {/* Actions */}
          <div className="form-actions">

            <button
              type="button"
              className="secondary-button"
              onClick={onBack}
            >
              Back to Dashboard
            </button>

            <button
              type="button"
              className="primary-button"
              onClick={handleNewScreening}
            >
              <Brain size={17} />

              New Screening

              <ChevronRight size={17} />
            </button>

          </div>

        </section>
      )}

    </div>
  );
}

export default SymptomScreening;