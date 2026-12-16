# Technical Debt

## Resolved or partially resolved
- Database startup: SQLite local fallback and TiDB/MySQL configuration support.
- Groq: optional initialization and bounded retry fallback.
- Pagination: added to patient and screening history endpoints.
- Frontend: environment-based API base URL.
- X-ray: pretrained DenseNet weights can be enabled with `DenseNet121_Weights.DEFAULT`.
- Screening stage: replaced medical-looking risk labels with a neutral screening label.

## Remaining blockers
- No symptom model artifacts are currently present.
- No X-ray model checkpoint is present.
- No X-ray dataset is present.
- No licensed X-ray source or dataset checksum has been supplied.
- Clinical validation has not been performed.
- The symptom dataset source and license need formal documentation.
- Full frontend component tests and end-to-end tests require test tooling to be added.
- TiDB credentials were not provided, so live database connectivity could not be validated.

## Explicit non-goals
The project does not claim regulatory approval, medical-device status, diagnostic accuracy, or calibrated probability estimates.
