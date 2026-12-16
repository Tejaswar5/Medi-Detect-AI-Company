# MediDetect AI — AI-Powered Healthcare Screening Platform

<p align="center">
  <strong>An intelligent healthcare screening platform combining machine learning, medical image analysis, and a modern web application.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/React-Frontend-61DAFB?logo=react" alt="React">
  <img src="https://img.shields.io/badge/ML-Scikit--learn-orange" alt="Machine Learning">
  <img src="https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker" alt="Docker">
  <img src="https://img.shields.io/badge/Status-Development-yellow" alt="Development">
</p>

<p align="center">
  <a href="https://github.com/Tejaswar5/Medi-Detect-AI">Repository</a> •
  <a href="https://github.com/Tejaswar5/Medi-Detect-AI-Company/tree/main">Source Code</a> •
  <a href="https://github.com/Tejaswar5/Medi-Detect-AI-Company/actions">GitHub Actions</a>
</p>

---

## 1. Project Overview

**MediDetect AI** is a full-stack healthcare screening application designed to demonstrate how machine learning, deep learning, and AI-assisted information services can be integrated into a healthcare-oriented software platform.

The application provides an interface for entering patient information, submitting symptoms for ML-based screening, uploading chest X-ray images through a dedicated screening workflow, and reviewing previously stored screening records.

It combines:

- A React-based frontend.
- A FastAPI backend.
- Machine learning models for symptom-based screening.
- A DenseNet121-based chest X-ray inference pipeline.
- Grad-CAM visualization support in the X-ray pipeline.
- SQLAlchemy-based database persistence.
- JWT-based authentication.
- Optional Groq-powered educational recommendations.
- Docker Compose configuration.
- Automated GitHub Actions workflows.

**Important:** MediDetect AI is an educational software project, not a clinically validated diagnostic system. It must not be used to diagnose diseases, prescribe treatment, or replace professional medical assessment.

## 2. Project Objectives

The main objectives are:

1. Build a complete healthcare-oriented web application.
2. Integrate machine learning into a real backend API.
3. Develop authenticated patient and screening workflows.
4. Implement symptom-based disease screening.
5. Develop a chest X-ray processing and inference pipeline.
6. Provide explainability support through Grad-CAM.
7. Persist screening records in a relational database.
8. Implement user-specific screening history.
9. Integrate optional LLM-based educational recommendations.
10. Apply security, testing, and deployment practices.

## 3. Core Features

### 3.1 User Authentication

- User registration.
- User login.
- Password hashing using bcrypt.
- JWT access-token generation.
- Bearer-token authentication for protected endpoints.
- Authentication validation.
- Rate limiting on registration and login.
- User-specific data access.

### 3.2 Patient Information Management

The backend supports patient information associated with screening records, including:

- Patient name.
- Age.
- Gender.
- Contact information.
- Email address.
- Blood group.
- User ownership association.

Patient records are stored through SQLAlchemy database models.

### 3.3 Symptom-Based Screening

The symptom screening module uses machine learning to process submitted symptoms.

The implemented pipeline includes:

1. Receive patient information and symptom input.
2. Normalize and match submitted symptoms against the model vocabulary.
3. Construct a binary feature vector.
4. Load the symptom prediction engine when required.
5. Generate ranked disease-screening predictions.
6. Return the top five predictions.
7. Generate optional educational recommendations.
8. Store the screening record in the database.
9. Make the screening available through the authenticated history API.

**Models and libraries:**

- Random Forest.
- XGBoost.
- Scikit-learn.
- NumPy.
- Pandas.
- Joblib.

The scores are uncalibrated model ranking scores. They must not be interpreted as clinical probabilities or the actual likelihood of a disease.

**Model availability:** The required Random Forest and XGBoost artifacts are excluded from Git. They must be supplied locally before symptom prediction can run from a clean checkout.

### 3.4 Chest X-Ray Screening

The backend includes a chest X-ray processing and inference pipeline.

Implemented capabilities include:

- Image upload endpoint.
- Patient information validation.
- Image validation and decoding.
- Image preprocessing using OpenCV.
- PyTorch-based model integration.
- DenseNet121 inference engine.
- Class prediction and probability handling.
- Grad-CAM visualization support.
- Screening persistence.
- Temporary upload cleanup.

**Important model limitation:** The trained DenseNet121 checkpoint and its evaluation dataset are not included in the repository. Consequently, actual X-ray inference is not currently verified or available in a clean installation. The API returns HTTP 503 when the required checkpoint is missing.

### 3.5 Screening History

The history module provides authenticated endpoints for retrieving:

- Patient records.
- Symptom screening records.
- X-ray screening records.

Features include:

- User ownership filtering.
- Pagination.
- Configurable page size.
- Total record counts.
- Newest-first ordering.

Users cannot retrieve another user's records through these owner-scoped history queries.

### 3.6 AI-Assisted Recommendations

The project integrates the Groq API as an optional educational recommendation service.

The integration is designed to provide supplementary guidance based on screening information.

Features include:

- Optional Groq API integration.
- Configurable model selection.
- Request timeout configuration.
- Bounded retries.
- Safe fallback behavior when the optional service is unavailable.

The LLM output is informational and must not be treated as medical advice.

### 3.7 API Health and Readiness

The backend exposes health and readiness endpoints.

- Health endpoint: checks whether the API service is responding.
- Readiness endpoint: reports database readiness and optional AI configuration status.

These endpoints help distinguish API availability from dependency readiness.

## 4. Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, Vite |
| Routing | React Router |
| API communication | Axios |
| UI utilities | Lucide React, CLSX, Tailwind Merge |
| Backend | Python 3.11, FastAPI |
| API server | Uvicorn |
| Database ORM | SQLAlchemy |
| Databases | SQLite, TiDB/MySQL-compatible configuration |
| Authentication | JWT, bcrypt, Passlib |
| Machine learning | Scikit-learn, Random Forest, XGBoost |
| Deep learning | PyTorch, Torchvision |
| Image processing | OpenCV, Pillow |
| Explainability | Grad-CAM implementation |
| AI integration | Groq API |
| Rate limiting | SlowAPI |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Testing | Pytest, HTTPX, ESLint, Vite production build |

## 5. System Architecture

MediDetect AI follows a frontend-backend architecture.

```text
                    USER
                      |
                      v
             REACT FRONTEND
                (Vite)
                      |
                 HTTP / API
                      |
                      v
              FASTAPI BACKEND
                      |
          +-----------+-----------+
          |           |           |
          v           v           v
      AUTH API    SYMPTOM API   X-RAY API
          |           |           |
          v           v           v
       JWT /       RF + XGB    DenseNet121
       bcrypt      inference    inference
                      |           |
                      |        Grad-CAM
                      |           |
                      +-----+-----+
                            |
                            v
                    SQLALCHEMY ORM
                            |
                            v
                    DATABASE LAYER
                      SQLite /
                     TiDB / MySQL
                            |
                            v
                  SCREENING HISTORY

                OPTIONAL INTEGRATION
                            |
                            v
                        GROQ API
```

### Architecture characteristics

- API routes are separated by application responsibility.
- ML models are loaded lazily when prediction requests require them.
- SQLAlchemy manages database operations.
- Authentication protects sensitive screening endpoints.
- Patient and screening records are associated with authenticated users.
- Optional AI services have fallback behavior.

See [ARCHITECTURE.md](ARCHITECTURE.md) for additional details.

## 6. Repository Structure

The following are the main application directories and important files.

```text
Medi-Detect-AI-Company/
│
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── other configured workflows
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   │
│   │   ├── database/
│   │   │   ├── connection.py
│   │   │   └── models.py
│   │   │
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── symptom.py
│   │   │   ├── xray.py
│   │   │   └── history.py
│   │   │
│   │   ├── schemas/
│   │   │
│   │   ├── services/
│   │   │
│   │   ├── ml/
│   │   │   ├── symptom/
│   │   │   │   └── artifacts/
│   │   │   └── xray/
│   │   │       └── artifacts/
│   │   │
│   │   └── utils/
│   │
│   ├── tests/
│   ├── data/
│   ├── reports/
│   ├── requirements.txt
│   ├── pytest.ini
│   └── .env.example
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── docker-compose.yml
├── ARCHITECTURE.md
├── DEPLOYMENT.md
├── ENVIRONMENT_SETUP.md
├── ML_ACCURACY_AUDIT.md
├── MODEL_TRAINING.md
├── SECURITY.md
├── TESTING_REPORT.md
├── .gitignore
└── README.md
```

## 7. Installation and Local Setup

### Prerequisites

Install the following:

- Git.
- Python 3.11.
- Node.js 20.
- npm.
- Docker Desktop (optional, for containerized execution).

A database is configured automatically using SQLite by default when no external database configuration is supplied.

### Step 1: Clone the repository

```bash
git clone https://github.com/Tejaswar5/Medi-Detect-AI-Company.git
```

```bash
cd Medi-Detect-AI-Company
```

### Step 2: Configure the backend

Open a terminal in the project root.

**Windows PowerShell:**

```powershell
Set-Location backend
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
```

```powershell
pip install -r requirements.txt
```

Create the environment file:

```powershell
Copy-Item .env.example .env
```

Edit `backend/.env` and configure the required values.

Start the backend:

```powershell
uvicorn app.main:app --reload
```

Backend address:

http://127.0.0.1:8000

### Step 3: Configure the frontend

Open a second terminal.

```powershell
Set-Location frontend
```

Install dependencies:

```powershell
npm ci
```

Start the development server:

```powershell
npm run dev
```

Frontend address:

http://127.0.0.1:5173

### Step 4: Open the API documentation

FastAPI automatically provides interactive API documentation.

http://127.0.0.1:8000/docs

Use Swagger UI to inspect endpoints, authentication requirements, request schemas, and response schemas.

### Step 5: Verify backend health

Open:

http://127.0.0.1:8000/api/v1/health

Readiness:

http://127.0.0.1:8000/api/v1/ready

A successful health response confirms that the API is responding. A readiness response provides additional database and optional AI service information.

## 8. Docker Deployment

The repository includes a Docker Compose configuration for the backend and frontend.

Before starting Docker Compose, create the backend environment file:

**Windows PowerShell:**

```powershell
Copy-Item backend/.env.example backend/.env
```

Review and configure the environment values.

Build and start the services:

```powershell
docker compose up --build
```

Stop the services:

```powershell
docker compose down
```

Stop services and remove the Compose-managed database volume:

```powershell
docker compose down -v
```

**Warning:** The last command removes persisted application data stored in the Compose volume. Use it only when you intend to delete that data.

### Docker services

| Service | Purpose | Port |
|---|---|---|
| Backend | FastAPI application | 8000 |
| Frontend | Web application | 5173 |
| Backend data | Persistent Docker volume | Internal |

Docker Compose includes a backend health check and configures the frontend to depend on backend health.

This repository contains deployment configuration; it does not imply that a public production deployment is currently available.

## 9. Environment Variables

Backend configuration is managed through `backend/.env`.

| Variable | Purpose |
|---|---|
| `ENVIRONMENT` | Development or production environment |
| `DATABASE_URL` | Optional SQLAlchemy database URL |
| `TIDB_HOST` | TiDB/MySQL database host |
| `TIDB_PORT` | Database port |
| `TIDB_USER` | Database username |
| `TIDB_PASSWORD` | Database password |
| `TIDB_DATABASE` | Database name |
| `MEDIDETECT_JWT_SECRET` | JWT signing secret |
| `FRONTEND_ORIGINS` | Allowed frontend origins |
| `GROQ_API_KEY` | Optional Groq API credential |
| `GROQ_MODEL` | Groq model selection |
| `GROQ_TIMEOUT_SECONDS` | Groq request timeout |
| `XRAY_FILE_TTL_HOURS` | Temporary X-ray file retention |
| `VITE_API_BASE_URL` | Frontend API base URL |

**Security rules:**

- Never commit `.env` files.
- Never expose backend credentials through frontend `VITE_*` variables.
- Use a strong JWT secret in production.
- Keep API credentials in backend runtime configuration.

Refer to [ENVIRONMENT_SETUP.md](ENVIRONMENT_SETUP.md).

## 10. API Endpoints

The application exposes the following principal API routes.

| Method | Endpoint | Purpose | Authentication |
|---|---|---|---|
| GET | `/` | API welcome response | No |
| GET | `/api/v1/health` | Health check | No |
| GET | `/api/v1/ready` | Readiness check | No |
| POST | `/api/v1/auth/register` | User registration | No |
| POST | `/api/v1/auth/login` | User login | No |
| POST | `/api/v1/symptom/predict` | Symptom screening | Yes |
| POST | `/api/v1/xray/predict` | X-ray screening | Yes |
| GET | `/api/v1/history/patients` | Patient history | Yes |
| GET | `/api/v1/history/symptoms` | Symptom screening history | Yes |
| GET | `/api/v1/history/xray` | X-ray screening history | Yes |

Authentication uses Bearer tokens for protected endpoints.

For complete request and response schemas, use the interactive Swagger documentation:

http://127.0.0.1:8000/docs

## 11. Machine Learning Methodology

### Symptom screening

The symptom module uses a normalized symptom vocabulary and binary feature representation.

The inference workflow:

1. Accept symptom input.
2. Normalize the submitted symptom names.
3. Match symptoms to the model vocabulary.
4. Generate a feature vector.
5. Run Random Forest and XGBoost inference.
6. Combine and rank model outputs.
7. Return screening predictions.

The scores are not calibrated clinical probabilities.

### X-ray processing

The X-ray pipeline is designed around DenseNet121 transfer learning.

Its processing workflow includes:

1. Receive the uploaded image.
2. Validate the image.
3. Decode the image.
4. Apply preprocessing.
5. Load the trained model checkpoint.
6. Generate model inference.
7. Produce class scores.
8. Generate Grad-CAM visualization support.

The trained checkpoint and independently evaluated dataset are currently absent. Therefore, this pipeline must not be described as clinically validated or operationally verified.

### Dataset quality and model training

The repository includes model-training safeguards and dataset audit documentation.

The current disease-profile dataset contains 644 rows and 611 disease labels. It lacks patient identifiers and independent train/validation/test partitions.

The project therefore prevents the current dataset from being used as a new clinically meaningful training dataset.

Read:

- [MODEL_TRAINING.md](MODEL_TRAINING.md)
- [ML_ACCURACY_AUDIT.md](ML_ACCURACY_AUDIT.md)

## 12. Security Implementation

Security-related measures implemented in the backend include:

- Password hashing using bcrypt.
- JWT authentication.
- Protected screening and history routes.
- User ownership filtering.
- Registration and login rate limiting.
- Symptom and X-ray request rate limiting.
- Input validation.
- Image upload validation.
- SQLAlchemy parameterized database operations.
- Restricted CORS configuration.
- Temporary X-ray file cleanup.
- Safe error responses.
- Environment-based secret configuration.

The project has not undergone formal HIPAA, regulatory, penetration-testing, or clinical security certification.

Read [SECURITY.md](SECURITY.md).

## 13. Testing and Quality Assurance

The repository includes a maintained backend test suite and frontend build/lint configuration.

The documented validation results include:

| Validation | Previously documented result |
|---|---|
| Backend Pytest suite | 11 passed |
| Backend bytecode compilation | Passed |
| Python dependency consistency | Passed |
| Frontend ESLint | Passed |
| Frontend production build | Passed |
| API health check | HTTP 200 |
| API readiness check | HTTP 200 with database connected |
| Authentication validation | Tested |
| Protected history access | Tested |
| Symptom screening workflow | Manually exercised |
| Browser workflow | Manually exercised |

These are previously documented local results, not a claim that the latest GitHub Actions run has passed.

### Automated CI workflow

The GitHub Actions workflow is configured to validate:

1. Backend Python compilation.
2. Backend dependency installation.
3. Backend Pytest execution.
4. Frontend dependency installation.
5. Frontend production build.
6. Docker Compose configuration.

View workflow runs:

https://github.com/Tejaswar5/Medi-Detect-AI-Company/actions

See [TESTING_REPORT.md](TESTING_REPORT.md) for the documented testing scope and limitations.

## 14. Known Limitations

Transparency about limitations is important for this project.

### Symptom model limitations

- The disease-profile dataset is sparse.
- Many disease labels have only one profile.
- The data does not contain patient-level identifiers.
- The scores are not calibrated clinical probabilities.
- The current dataset is not suitable for independent clinical evaluation.
- The locally available symptom model artifacts are not included in Git.

### X-ray model limitations

- The trained DenseNet121 checkpoint is not included.
- A suitable independently evaluated X-ray dataset has not been supplied.
- X-ray inference is not verified in a clean installation.
- The X-ray endpoint returns HTTP 503 when the checkpoint is unavailable.

### Application limitations

- Groq integration requires an API key for live AI text guidance.
- The project is not a clinically validated product.
- No public production deployment is claimed.
- No formal regulatory or HIPAA certification is claimed.
- Frontend component tests and a maintained automated browser E2E suite are not currently documented.

## 15. Future Improvements

Potential development directions include:

- Obtain properly licensed, patient-level medical datasets.
- Improve symptom vocabulary matching.
- Evaluate models using patient-independent train, validation, and test partitions.
- Calibrate model scores using appropriate validation data.
- Obtain and independently evaluate a suitable chest X-ray model.
- Improve X-ray explanation visualization.
- Expand automated API and frontend tests.
- Add automated browser end-to-end testing.
- Improve observability and structured logging.
- Introduce database migrations and production deployment automation.
- Conduct security and privacy reviews.
- Evaluate clinical safety with qualified healthcare professionals.

These are proposed improvements, not claims that the functionality is already complete.

## 16. Documentation

| Document | Description |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | System architecture |
| [ENVIRONMENT_SETUP.md](ENVIRONMENT_SETUP.md) | Environment configuration |
| [MODEL_TRAINING.md](MODEL_TRAINING.md) | Model training safeguards |
| [ML_ACCURACY_AUDIT.md](ML_ACCURACY_AUDIT.md) | Dataset and model audit |
| [TESTING_REPORT.md](TESTING_REPORT.md) | Testing evidence |
| [SECURITY.md](SECURITY.md) | Security considerations |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Deployment instructions |

## 17. Disclaimer

MediDetect AI is developed for educational, research, and software engineering demonstration purposes.

It is not a medical device, diagnostic tool, or substitute for professional healthcare services.

Predictions and recommendations may be inaccurate or incomplete. Do not make medical decisions based on the output of this application. For severe or rapidly worsening symptoms, seek immediate professional medical assistance.

## 18. Author

**Developed by:** Tejaswar Kaluguri

- GitHub: https://github.com/Tejaswar5
- Project repository: https://github.com/Tejaswar5/Medi-Detect-AI-Company

---

<p align="center">
  <strong>MediDetect AI — Exploring the intersection of Artificial Intelligence and Healthcare Technology.</strong>
</p>