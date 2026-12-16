# API Documentation

Interactive OpenAPI documentation is available at `/docs` and `/redoc` when the FastAPI server is running.

Key endpoints:

- `GET /api/v1/health`
- `GET /api/v1/ready`
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/symptom/predict`
- `POST /api/v1/xray/predict`
- `GET /api/v1/history/patients?page=1&limit=20`
- `GET /api/v1/history/symptoms?page=1&limit=20`
- `GET /api/v1/history/xray?page=1&limit=20`

Screening and history routes use JWT bearer authentication. History endpoints enforce the authenticated `user_id` ownership filter.

Each history response includes `count` for items on the requested page and `total_count` for all matching records owned by the authenticated user. The frontend uses this total for accurate dashboard summaries and page navigation.

The symptom response includes the existing top prediction, up to five ranked candidates, matched and unrecognized submitted symptoms, a score interpretation, and general emergency guidance. Scores are uncalibrated model rankings, not clinical probabilities. They must not be used to rule in or rule out a condition. Test suggestions are not displayed in the frontend until their dataset source and clinical review are verified.
