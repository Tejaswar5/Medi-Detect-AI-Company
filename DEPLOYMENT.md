# Deployment

1. Generate a strong JWT secret.
2. Configure TiDB/MySQL or another supported SQLAlchemy database.
3. Set explicit frontend origins and `VITE_API_BASE_URL`.
4. Store Groq credentials only in backend runtime secrets.
5. Build with Docker Compose:

```powershell
docker compose up --build
```

Verify `/api/v1/health` and `/api/v1/ready`. Compose has no production database credentials and does not claim a deployed environment.
