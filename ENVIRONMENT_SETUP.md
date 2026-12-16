# Environment Setup

## Backend variables

| Variable | Purpose |
|---|---|
| `ENVIRONMENT` | `development` or `production`; production rejects the development JWT fallback |
| `TIDB_HOST` | TiDB/MySQL host |
| `TIDB_PORT` | TiDB/MySQL port, default `4000` |
| `TIDB_USER` | TiDB/MySQL user |
| `TIDB_PASSWORD` | TiDB/MySQL password |
| `TIDB_DATABASE` | Database name |
| `DATABASE_URL` | Optional SQLAlchemy URL; overrides TiDB fields |
| `GROQ_API_KEY` | Optional Groq API key; absent key disables only AI text guidance |
| `GROQ_MODEL` | Groq model name |
| `GROQ_TIMEOUT_SECONDS` | Groq request timeout |
| `MEDIDETECT_JWT_SECRET` | Required strong secret in production |
| `FRONTEND_ORIGINS` | Comma-separated CORS origins |
| `XRAY_FILE_TTL_HOURS` | Temporary X-ray retention period |

Frontend only uses `VITE_API_BASE_URL`; secrets must never be placed in `VITE_*` variables.

## Windows PowerShell

```powershell
cd backend
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Frontend:

```powershell
cd frontend
npm ci
npm run dev
```

## Linux/macOS

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

```bash
cd frontend
npm ci
npm run dev
```

The default local database is SQLite at `backend/data/medidetect.db` when no `DATABASE_URL` or complete TiDB settings are supplied.
