# Testing Report

## Executed validation

- Backend configured test suite (`backend\venv\Scripts\python.exe -m pytest -vv -ra`): **11 passed**. Pytest is intentionally scoped by `backend\pytest.ini` to the maintained `backend\tests` suite; it is not a claim that every script in the repository is a test.
- Backend bytecode compilation: passed.
- Backend dependency consistency (`pip check`): passed; no broken requirements.
- Frontend ESLint: passed.
- Frontend production build: passed (1,930 modules transformed).
- Live API `GET /api/v1/health`: HTTP 200, healthy.
- Live API `GET /api/v1/ready`: HTTP 200, database connected and AI assistant configured.
- Live invalid-login validation: malformed email HTTP 422; valid-format unknown email HTTP 401.
- Live protected history endpoints: unauthenticated requests returned HTTP 401.
- OpenAPI advertises Bearer authentication for symptom, X-ray, and history endpoints. Swagger Bearer authorization and a protected history request were previously exercised successfully (HTTP 200).
- Browser workflow: registration, login, authenticated symptom screening, recommendations, and history display succeeded against the running API. The synthetic user and its patient/symptom records were subsequently deleted and absence verified.
- Automated coverage includes registration/login, authenticated symptom prediction and persistence, owner-scoped patient/screening history, unknown symptoms (HTTP 422), missing/invalid/expired bearer tokens, feature-vector vocabulary shape, and X-ray missing-checkpoint behavior.

## Known limitations

- The X-ray checkpoint `densenet121_xray_best.pth` and X-ray dataset are absent. X-ray inference is **not verified**; the API responds with HTTP 503 when the checkpoint is missing and does not save the uploaded image.
- Symptom model artifacts are locally available but Git-ignored; a clean checkout must train or supply the artifacts before symptom prediction is available.
- The repository has no frontend component-test runner or automated browser E2E suite. The browser workflow was manually exercised.
- Pytest reports 11 dependency/framework deprecation warnings (FastAPI/Starlette lifecycle/TestClient, SlowAPI, and SQLAlchemy datetime usage); these did not fail tests.
