# Final Engineering Report

## Verified application behavior

- Live backend health and readiness return HTTP 200; readiness reports the database connected and AI assistant configured.
- Registration and login were exercised through the browser; login returned HTTP 200.
- The browser sent the bearer token for symptom screening; prediction, recommendation display, and history retrieval succeeded.
- Live Swagger Bearer authorization was exercised against a protected history endpoint and returned HTTP 200.
- Unknown symptoms are rejected with HTTP 422 instead of silently generating a prediction from an all-zero feature vector.
- History queries are paginated and scoped to the authenticated owner. Automated tests verify positive and cross-user-isolation cases.
- Protected routes reject missing, invalid, and expired tokens in automated tests.
- API errors no longer return raw exception text. Frontend request/error logging that could expose patient data or authorization details was removed.
- Synthetic live E2E data was cleaned up: the exact test user, one linked patient, and one linked symptom record were deleted and verified absent.

## Automated and build validation

- Configured backend pytest suite: **11 passed**.
- Backend bytecode compilation: passed.
- Backend `pip check`: passed.
- Frontend ESLint: passed.
- Frontend production build: passed (1,930 modules transformed).
- Live malformed-email login: HTTP 422; valid-format unknown-email login: HTTP 401.
- Live unauthenticated history requests: HTTP 401.

## Model and clinical limitations

- Symptom Random Forest and XGBoost artifacts are present locally but ignored by Git; clean deployments need to train or provide them. They share the expected 1,399-feature vocabulary and produce valid normalized ensemble probabilities.
- The available symptom evaluation covers only 63 of 644 rows because 581 rows belong to singleton classes. Previously measured macro F1 was approximately 0.578 and weighted F1 approximately 0.667 on that limited split; this is not evidence of clinical validity.
- The X-ray checkpoint `densenet121_xray_best.pth` and dataset are absent. X-ray inference is not verified; the API returns an actionable HTTP 503 before persisting an upload when the checkpoint is missing.
- Predictions are screening output, not medical diagnoses. Clinical validation and qualified medical review remain necessary.

## Operational and remaining notes

- Swagger documents HTTP Bearer security on symptom, X-ray, and history routes.
- Logout is client-side token removal; there is no server-side JWT revocation.
- The test suite is intentionally limited to `backend\tests` via `backend\pytest.ini`; manual smoke scripts under the ML package are not collected.
- The passing suite still emits 11 dependency/framework deprecation warnings.
- Earlier `npm ci` reported 10 dependency vulnerabilities (3 moderate, 6 high, 1 critical); no automated dependency upgrade was applied.
