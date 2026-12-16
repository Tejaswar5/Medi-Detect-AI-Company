# Architecture

The application has a React/Vite frontend and a FastAPI backend. FastAPI routers handle authentication, symptom prediction, X-ray upload/prediction, and owner-scoped history.

SQLAlchemy models persist users, patients, symptom screenings, and X-ray screenings. The database supports TiDB/MySQL or a local SQLite fallback.

The symptom engine loads serialized Random Forest and XGBoost artifacts lazily. The X-ray engine loads a DenseNet121 checkpoint lazily and generates Grad-CAM for the predicted class. Groq is an optional enrichment service with bounded retries and a safe fallback.
