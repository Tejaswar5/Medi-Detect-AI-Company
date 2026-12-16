# Project Audit

## Original condition
MediDetect AI was an existing FastAPI + React application with symptom and chest X-ray modules. The audit found the following high-impact gaps:

- Database credentials were required during module import, preventing local use and unrelated endpoint startup.
- The Groq service raised during construction when `GROQ_API_KEY` was absent.
- JWT configuration used a development fallback.
- History endpoints did not paginate results.
- The FastAPI app had no explicit database-ready endpoint or startup table creation.
- The frontend API URL was hardcoded.
- Symptom training scripts trained on the full dataset and did not save evaluation reports.
- The X-ray training pipeline used random splitting and did not implement reproducible class-balanced or independent test evaluation.
- DenseNet transfer learning did not load valid pretrained weights.
- No trained symptom or X-ray artifacts or X-ray dataset directories were present.
- The Docker and CI surfaces were missing.
- The X-ray screen label could be interpreted as a severity/risk label; this is not a medically validated stage.

## Current verification

- Live health and readiness checks return HTTP 200; readiness reports a connected database.
- Browser-tested registration, login, bearer-authenticated symptom analysis, recommendation display, and history retrieval succeeded.
- The maintained backend suite passes: 11 tests. Frontend lint and production build also pass.
- The X-ray checkpoint and dataset are absent, so X-ray inference is not verified. The API returns HTTP 503 if the checkpoint is missing.
- Symptom artifacts currently exist only in the local workspace and are ignored by Git; clean deployments must generate or supply them.
- Do not treat symptom screening output or the limited dataset evaluation as clinically validated diagnosis.

## Empty package files
The following empty `__init__.py` files are intentional Python package markers:

- `backend/app/__init__.py`
- `backend/app/database/__init__.py`
- `backend/app/routes/__init__.py`
- `backend/app/schemas/__init__.py`

No placeholder implementation is inferred from those files.

## Security findings
- Password hashing is already bcrypt-based.
- JWT auth is present, but production secret validation was missing.
- Registration/login rate limits existed.
- Several route exception handlers previously exposed exception text.
- CORS was allowlist-based.
- X-ray upload validation already enforced extension, content type, size, dimensions, and decoding.
- Symptom history and X-ray history already join/filter by the authenticated owner.
