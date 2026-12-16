import { useEffect, useRef, useState } from "react";
import api, { getApiErrorMessage } from "../api";
import {
  Activity,
  AlertCircle,
  Brain,
  ChevronRight,
  Image as ImageIcon,
  Loader2,
  Mail,
  Phone,
  SlidersHorizontal,
  Upload,
  UserRound,
  X,
} from "lucide-react";
import chestXrayGuide from "../assets/chest-xray-guide.svg";


function XRayScreening({ onBack }) {
  const [formData, setFormData] = useState({
    name: "",
    phone: "",
    email_id: "",
    blood_group: "",
    age: "",
    gender: "",
  });

  const [xrayFile, setXrayFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const [opacity, setOpacity] = useState(0.65);
  const [threshold, setThreshold] = useState(0.5);

  const [processedHeatmap, setProcessedHeatmap] = useState("");
  const [processedOverlay, setProcessedOverlay] = useState("");

  const originalCanvasRef = useRef(null);
  const heatmapCanvasRef = useRef(null);

  useEffect(() => {
    if (!previewUrl) {
      return;
    }

    return () => URL.revokeObjectURL(previewUrl);
  }, [previewUrl]);

  const handleChange = (event) => {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleFileChange = (event) => {
    const file = event.target.files?.[0];

    setError("");

    if (!file) {
      return;
    }

    if (!["image/png", "image/jpeg"].includes(file.type)) {
      setError("Choose a PNG or JPEG image, as required by the X-ray service.");
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError("The X-ray image must be 10 MB or smaller.");
      return;
    }

    setXrayFile(file);

    const objectUrl = URL.createObjectURL(file);
    setPreviewUrl(objectUrl);
  };

  const removeFile = () => {
    setXrayFile(null);
    setPreviewUrl("");

    const fileInput =
      document.getElementById("xray_file");

    if (fileInput) {
      fileInput.value = "";
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    setError("");
    setResult(null);

    if (!formData.name.trim()) {
      setError("Please enter the patient name.");
      return;
    }

    if (!formData.phone.trim()) {
      setError("Please enter the phone number.");
      return;
    }

    if (!formData.email_id.trim()) {
      setError("Please enter the email address.");
      return;
    }

    if (!formData.blood_group) {
      setError("Please select the blood group.");
      return;
    }

    if (!formData.age) {
      setError("Please enter the age.");
      return;
    }

    if (
      Number(formData.age) < 1 ||
      Number(formData.age) > 120
    ) {
      setError(
        "Please enter a valid age between 1 and 120."
      );
      return;
    }

    if (!formData.gender) {
      setError("Please select the gender.");
      return;
    }

    if (!xrayFile) {
      setError("Please upload an X-ray image.");
      return;
    }

    try {
      setLoading(true);

      const data = new FormData();

      data.append("patient_name", formData.name.trim());
      data.append("phone", formData.phone.trim());
      data.append("email_id", formData.email_id.trim());
      data.append("blood_group", formData.blood_group);
      data.append("age", Number(formData.age));
      data.append("gender", formData.gender);
      data.append("image", xrayFile);

      const response = await api.post(
        "/xray/predict",
        data,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );

      setResult(response.data);

    } catch (err) {
      if (err.response) {
        setError(
          getApiErrorMessage(
            err,
            "The backend could not process the X-ray."
          )
        );
      } else if (err.request) {
        setError(
          "Unable to connect to the MediDetect AI backend. Please make sure FastAPI is running."
        );
      } else {
        setError(
          "Something went wrong while processing the X-ray."
        );
      }
    } finally {
      setLoading(false);
    }
  };

  /*
   * Process the returned Grad-CAM heatmap.
   *
   * Threshold:
   * Removes low-intensity heatmap pixels.
   *
   * Opacity:
   * Controls how strongly the heatmap appears
   * over the original X-ray.
   */
  useEffect(() => {
    if (!result?.xray_images?.original) {
      return;
    }

    if (!result?.xray_images?.heatmap) {
      return;
    }

    const originalImage = new Image();
    const heatmapImage = new Image();

    originalImage.onload = () => {
      heatmapImage.onload = () => {
        const width = originalImage.naturalWidth;
        const height = originalImage.naturalHeight;

        if (!width || !height) {
          return;
        }

        const originalCanvas =
          originalCanvasRef.current;

        const heatmapCanvas =
          heatmapCanvasRef.current;

        if (!originalCanvas || !heatmapCanvas) {
          return;
        }

        originalCanvas.width = width;
        originalCanvas.height = height;

        heatmapCanvas.width = width;
        heatmapCanvas.height = height;

        const originalContext =
          originalCanvas.getContext("2d");

        const heatmapContext =
          heatmapCanvas.getContext("2d");

        originalContext.clearRect(
          0,
          0,
          width,
          height
        );

        heatmapContext.clearRect(
          0,
          0,
          width,
          height
        );

        originalContext.drawImage(
          originalImage,
          0,
          0,
          width,
          height
        );

        heatmapContext.drawImage(
          heatmapImage,
          0,
          0,
          width,
          height
        );

        const originalData =
          originalContext.getImageData(
            0,
            0,
            width,
            height
          );

        const heatmapData =
          heatmapContext.getImageData(
            0,
            0,
            width,
            height
          );

        const outputData =
          originalContext.createImageData(
            width,
            height
          );

        for (
          let i = 0;
          i < heatmapData.data.length;
          i += 4
        ) {
          const originalRed =
            originalData.data[i];

          const originalGreen =
            originalData.data[i + 1];

          const originalBlue =
            originalData.data[i + 2];

          const heatRed =
            heatmapData.data[i];

          const heatGreen =
            heatmapData.data[i + 1];

          const heatBlue =
            heatmapData.data[i + 2];

          /*
           * Estimate heatmap intensity from
           * the strongest color channel.
           */
          const intensity =
            Math.max(
              heatRed,
              heatGreen,
              heatBlue
            ) / 255;

          /*
           * Pixels below threshold become
           * transparent.
           */
          if (intensity < threshold) {
            outputData.data[i] =
              originalRed;

            outputData.data[i + 1] =
              originalGreen;

            outputData.data[i + 2] =
              originalBlue;

            outputData.data[i + 3] =
              255;

            continue;
          }

          /*
           * Blend original X-ray with
           * Grad-CAM heatmap.
           */
          outputData.data[i] =
            originalRed * (1 - opacity) +
            heatRed * opacity;

          outputData.data[i + 1] =
            originalGreen * (1 - opacity) +
            heatGreen * opacity;

          outputData.data[i + 2] =
            originalBlue * (1 - opacity) +
            heatBlue * opacity;

          outputData.data[i + 3] =
            255;
        }

        originalContext.putImageData(
          outputData,
          0,
          0
        );

        setProcessedOverlay(
          originalCanvas.toDataURL("image/png")
        );

        setProcessedHeatmap(
          heatmapCanvas.toDataURL("image/png")
        );
      };

      heatmapImage.src =
        result.xray_images.heatmap;
    };

    originalImage.src =
      result.xray_images.original;

  }, [result, opacity, threshold]);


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

          <span>
            AI SCREENING MODULE
          </span>

          <h3>
            X-Ray Screening
          </h3>

          <p>
            Upload a chest X-ray for AI-based image
            screening and Grad-CAM visualization.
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

                <h3>
                  Patient Information
                </h3>

                <p>
                  Enter the patient's basic information.
                </p>

              </div>

            </div>


            <div className="form-grid">

              <div className="form-field">

                <label htmlFor="xray-name">
                  Patient Name
                </label>

                <input
                  id="xray-name"
                  name="name"
                  type="text"
                  placeholder="Enter patient name"
                  value={formData.name}
                  onChange={handleChange}
                  disabled={loading}
                />

              </div>


              <div className="form-field">

                <label htmlFor="xray-phone">
                  Phone Number
                </label>

                <div className="input-with-icon">

                  <Phone size={16} />

                  <input
                    id="xray-phone"
                    name="phone"
                    type="tel"
                    placeholder="Enter phone number"
                    value={formData.phone}
                    onChange={handleChange}
                    disabled={loading}
                  />

                </div>

              </div>


              <div className="form-field">

                <label htmlFor="xray-email">
                  Email Address
                </label>

                <div className="input-with-icon">

                  <Mail size={16} />

                  <input
                    id="xray-email"
                    name="email_id"
                    type="email"
                    placeholder="Enter email address"
                    value={formData.email_id}
                    onChange={handleChange}
                    disabled={loading}
                  />

                </div>

              </div>


              <div className="form-field">

                <label htmlFor="xray-blood-group">
                  Blood Group
                </label>

                <select
                  id="xray-blood-group"
                  name="blood_group"
                  value={formData.blood_group}
                  onChange={handleChange}
                  disabled={loading}
                >

                  <option value="">
                    Select blood group
                  </option>

                  <option value="A+">
                    A+
                  </option>

                  <option value="A-">
                    A-
                  </option>

                  <option value="B+">
                    B+
                  </option>

                  <option value="B-">
                    B-
                  </option>

                  <option value="AB+">
                    AB+
                  </option>

                  <option value="AB-">
                    AB-
                  </option>

                  <option value="O+">
                    O+
                  </option>

                  <option value="O-">
                    O-
                  </option>

                </select>

              </div>


              <div className="form-field">

                <label htmlFor="xray-age">
                  Age
                </label>

                <input
                  id="xray-age"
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


              <div className="form-field">

                <label htmlFor="xray-gender">
                  Gender
                </label>

                <select
                  id="xray-gender"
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
              X-RAY UPLOAD
          ================================================== */}

          <section className="form-card">

            <div className="form-card-header">

              <div className="form-section-icon cyan">
                <ImageIcon size={18} />
              </div>

              <div>

                <h3>
                  X-Ray Image
                </h3>

                <p>
                  Upload a chest X-ray image for AI
                  analysis.
                </p>

              </div>

            </div>


            {!xrayFile ? (

              <label
                htmlFor="xray_file"
                className="xray-upload-area"
              >

                <div className="xray-upload-icon">
                  <Upload size={25} />
                </div>

                <img
                  className="xray-upload-illustration"
                  src={chestXrayGuide}
                  alt=""
                  aria-hidden="true"
                />

                <h3>
                  Upload X-Ray
                </h3>

                <p>
                  Click to select a chest X-ray image
                </p>

                <span>
                  PNG, JPG or JPEG
                </span>

                <input
                  id="xray_file"
                  type="file"
                  accept="image/png,image/jpeg,image/jpg"
                  onChange={handleFileChange}
                  disabled={loading}
                  hidden
                />

              </label>

            ) : (

              <div className="xray-preview-container">

                <div className="xray-preview-header">

                  <div>

                    <span>
                      Selected X-Ray
                    </span>

                    <strong>
                      {xrayFile.name}
                    </strong>

                  </div>

                  <button
                    type="button"
                    className="remove-xray-button"
                    onClick={removeFile}
                    disabled={loading}
                  >
                    <X size={16} />
                  </button>

                </div>


                <div className="xray-preview">

                  <img
                    src={previewUrl}
                    alt="Uploaded X-ray preview"
                  />

                </div>

              </div>

            )}

          </section>


          {/* ERROR */}

          {error && (

            <div className="form-error">

              <AlertCircle size={16} />

              <span>
                {error}
              </span>

            </div>

          )}


          {/* ACTIONS */}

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

                  Analyzing X-Ray...

                </>

              ) : (

                <>
                  <Brain size={17} />

                  Analyze X-Ray

                  <ChevronRight size={17} />
                </>

              )}

            </button>

          </div>


          {/* DISCLAIMER */}

          <div className="form-disclaimer">

            <span>
              AI screening output is informational only
              and does not constitute a medical diagnosis.
            </span>

          </div>

        </form>

      ) : (

        /* ==================================================
           X-RAY RESULT
        ================================================== */

        <section className="screening-result">

          {/* SUCCESS */}

          <div className="result-success">

            <Activity size={22} />

            <div>

              <h3>
                X-ray screening response
              </h3>

              <p>
                Model output is unvalidated and must be reviewed by a qualified
                healthcare professional.
              </p>

            </div>

          </div>


          {/* ==================================================
              PATIENT INFORMATION
          ================================================== */}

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
                <span>
                  Name
                </span>

                <strong>
                  {result.patient.name}
                </strong>
              </div>


              <div>
                <span>
                  Age
                </span>

                <strong>
                  {result.patient.age}
                </strong>
              </div>


              <div>
                <span>
                  Gender
                </span>

                <strong>
                  {result.patient.gender}
                </strong>
              </div>


              <div>
                <span>
                  Blood Group
                </span>

                <strong>
                  {result.patient.blood_group}
                </strong>
              </div>

            </div>

          </div>


          {/* ==================================================
              PREDICTION
          ================================================== */}

          <div className="result-card prediction-card">

            <div className="result-card-header">

              <Brain size={18} />

              <div>

                <h3>
                  AI Screening Result
                </h3>

                <p>
                  DenseNet121 X-ray classification
                </p>

              </div>

            </div>


            <div className="prediction-main">

              <div className="prediction-disease">

                <span>
                  Top-ranked model candidate (not confirmed)
                </span>

                <h2>
                  {result.prediction.disease}
                </h2>

              </div>


              <div className="prediction-confidence">

                <span>
                  Uncalibrated model score
                </span>

                <strong>
                  {Number(result.prediction.confidence).toFixed(4)}
                </strong>

              </div>

            </div>

            <p className="form-disclaimer">
              Scores are uncalibrated model outputs, not clinical probabilities
              or a diagnosis. A low score cannot rule out a serious condition.
            </p>


            {/* CLASS PROBABILITIES */}

            <div className="probability-section">

              <div className="probability-header">

                <span>
                  Model output scores (uncalibrated)
                </span>

              </div>


              <div className="probability-list">

                {Object.entries(
                  result.prediction.class_probabilities
                ).map(([className, probability]) => (

                  <div
                    className="probability-row"
                    key={className}
                  >

                    <div className="probability-label">

                      <span>
                        {className}
                      </span>

                      <strong>
                        {Number(probability).toFixed(4)}
                      </strong>

                    </div>

                    <div className="probability-bar">

                      <div
                        className="probability-fill"
                        style={{
                          width: `${
                            probability * 100
                          }%`,
                        }}
                      />

                    </div>

                  </div>

                ))}

              </div>

            </div>

          </div>


          {/* ==================================================
              GRAD-CAM VIEWER
          ================================================== */}

          <div className="result-card">

            <div className="result-card-header">

              <div className="form-section-icon cyan">
                <SlidersHorizontal size={18} />
              </div>

              <div>

                <h3>
                  X-Ray Explainability
                </h3>

                <p>
                  Grad-CAM visualization of regions
                  contributing to the model output.
                </p>

              </div>

            </div>


            {/* VIEWER */}

            <div className="gradcam-grid">

              {/* ORIGINAL */}

              <div className="gradcam-panel">

                <div className="gradcam-panel-header">
                  <span>
                    Original X-Ray
                  </span>
                </div>

                <div className="gradcam-image-container">

                  <img
                    src={result.xray_images.original}
                    alt="Original X-ray"
                  />

                </div>

              </div>


              {/* HEATMAP */}

              <div className="gradcam-panel">

                <div className="gradcam-panel-header">
                  <span>
                    Grad-CAM Heatmap
                  </span>
                </div>

                <div className="gradcam-image-container">

                  <img
                    src={
                      processedHeatmap ||
                      result.xray_images.heatmap
                    }
                    alt="Grad-CAM heatmap"
                  />

                </div>

              </div>


              {/* OVERLAY */}

              <div className="gradcam-panel gradcam-overlay-panel">

                <div className="gradcam-panel-header">

                  <span>
                    X-Ray + Grad-CAM Overlay
                  </span>

                  <span className="live-indicator">
                    LIVE
                  </span>

                </div>

                <div className="gradcam-image-container">

                  <img
                    src={
                      processedOverlay ||
                      result.xray_images.overlay
                    }
                    alt="X-ray Grad-CAM overlay"
                  />

                </div>

              </div>

            </div>


            {/* ==================================================
                CONTROLS
            ================================================== */}

            <div className="gradcam-controls">

              {/* OPACITY */}

              <div className="visual-control">

                <div className="visual-control-header">

                  <span>
                    Heatmap Opacity
                  </span>

                  <strong>
                    {Math.round(opacity * 100)}%
                  </strong>

                </div>

                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  value={opacity}
                  onChange={(event) =>
                    setOpacity(
                      Number(event.target.value)
                    )
                  }
                />

              </div>


              {/* THRESHOLD */}

              <div className="visual-control">

                <div className="visual-control-header">

                  <span>
                    Heatmap Threshold
                  </span>

                  <strong>
                    {Math.round(threshold * 100)}%
                  </strong>

                </div>

                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  value={threshold}
                  onChange={(event) =>
                    setThreshold(
                      Number(event.target.value)
                    )
                  }
                />

              </div>

            </div>


            <div className="gradcam-legend">

              <span className="legend-hot">
                Higher activation
              </span>

              <span className="legend-low">
                Lower activation
              </span>

            </div>

          </div>


          {/* ==================================================
              AI RECOMMENDATIONS
          ================================================== */}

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


            {/* FOOD */}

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


            {/* PRECAUTIONS */}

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


            {/* GENERAL GUIDANCE */}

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


            {/* MEDICAL HELP */}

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


          {/* ==================================================
              DISCLAIMER
          ================================================== */}

          <div className="result-disclaimer">

            <AlertCircle size={17} />

            <span>
              {result.disclaimer}
            </span>

          </div>


          {/* ==================================================
              ACTIONS
          ================================================== */}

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
              onClick={() => {
                setResult(null);
                setError("");
                setProcessedHeatmap("");
                setProcessedOverlay("");
              }}
            >

              <Brain size={17} />

              New X-Ray Screening

              <ChevronRight size={17} />

            </button>

          </div>


          {/* Hidden canvases used for Grad-CAM processing */}

          <canvas
            ref={originalCanvasRef}
            style={{ display: "none" }}
          />

          <canvas
            ref={heatmapCanvasRef}
            style={{ display: "none" }}
          />

        </section>

      )}

    </div>
  );
}

export default XRayScreening;