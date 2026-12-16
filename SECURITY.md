# Security

- Do not commit `.env`, API keys, database passwords, patient uploads, or model checkpoints.
- Set a long random `MEDIDETECT_JWT_SECRET` in production.
- Use HTTPS and explicit CORS origins behind a reverse proxy.
- Passwords are stored using bcrypt.
- Registration and login are rate limited.
- Uploads are validated by extension, content type, content decoding, dimensions, and size.
- Database queries use SQLAlchemy parameterization.
- API responses and logs avoid database exception details.
- Live Groq access is optional; no key is required to start unrelated endpoints.

This project has not undergone formal clinical, regulatory, or HIPAA compliance validation.
