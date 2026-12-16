# MediDetect AI

MediDetect AI is a full-stack healthcare screening platform with symptom-based machine-learning analysis and chest X-ray image screening.

## Features

- JWT registration/login
- Symptom screening with top-five screening predictions
- Chest X-ray upload, DenseNet121 prediction, and Grad-CAM visualization
- Owner-scoped screening history with pagination
- Optional Groq educational guidance with safe fallback behavior
- FastAPI health/readiness endpoints
- React/Vite responsive dashboard
- Docker Compose local environment
- GitHub Actions build and dependency audit workflows

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md). Frontend: React/Vite. Backend: FastAPI/SQLAlchemy. Data: TiDB/MySQL or local SQLite. ML: scikit-learn/XGBoost for symptoms and PyTorch/DenseNet121 for X-rays.

## Setup

See [ENVIRONMENT_SETUP.md](ENVIRONMENT_SETUP.md) for all variables and Windows/Linux commands.
See [MODEL_TRAINING.md](MODEL_TRAINING.md) for the dataset audit and training preflight. The current disease-profile CSV is too sparse and has no patient-level splits; it cannot safely produce a deployable symptom model. Locally present model artifacts are ignored by Git and are not clinical validation evidence.

```powershell
docker compose up --build
```

Backend: `http://127.0.0.1:8000/docs`

Frontend: `http://127.0.0.1:5173`

## ML methodology

Symptom inputs use exact normalized vocabulary matches and binary features. The current model scores are uncalibrated rankings, not clinical probabilities. See [ML_ACCURACY_AUDIT.md](ML_ACCURACY_AUDIT.md) and the generated dataset audit for evidence and limitations.

X-ray training uses ImageFolder classes, train/validation/test transforms, ImageNet normalization, and DenseNet121 transfer learning. Independent test metrics and Grad-CAM require a licensed dataset and model checkpoint that were not supplied.

## Healthcare limitations

MediDetect AI is educational and informational screening software, not a diagnostic system. Prediction scores are not claimed to be calibrated or severity measures. The interface requires professional medical assessment and directs urgent symptoms toward emergency care.

## Security

See [SECURITY.md](SECURITY.md). Secrets are supplied by environment variables and excluded from source control. There is no clinical validation or regulatory certification.

## Testing and deployment

See [TESTING_REPORT.md](TESTING_REPORT.md) and [DEPLOYMENT.md](DEPLOYMENT.md).
