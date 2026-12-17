# Installation — Windows development environment

## Prerequisites
Python 3.13.1 (tested), PostgreSQL 18 on port 5433 (tested), Git, Node.js/npm compatible with the locked frontend dependencies. Check `node --version` and `npm --version`; exact tested Node version was not supplied. Use the repository root as the working directory.

## 1. Dependencies
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-milestone4.txt
python -m pip check
cd ..\frontend
npm ci
cd ..
```
Both requirements files are needed because resume parsing dependencies are listed separately. If a pinned package cannot be resolved, stop and investigate rather than silently replacing it.

## 2. Database bootstrap (fresh installation only)
Use pgAdmin or psql as a PostgreSQL administrator. Existing installations should not recreate roles or databases. Create login roles `skillmirror_dev_migrator` and `skillmirror_dev_app` with separate strong passwords using the admin UI or psql `\password`. Create database `skillmirror_dev` owned by the migrator. Connect to that database as admin and execute:
```sql
CREATE SCHEMA skillmirror AUTHORIZATION skillmirror_dev_migrator;
CREATE SCHEMA migration AUTHORIZATION skillmirror_dev_migrator;
GRANT CONNECT ON DATABASE skillmirror_dev TO skillmirror_dev_app;
GRANT USAGE ON SCHEMA skillmirror TO skillmirror_dev_app;
ALTER DEFAULT PRIVILEGES FOR ROLE skillmirror_dev_migrator IN SCHEMA skillmirror GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO skillmirror_dev_app;
ALTER DEFAULT PRIVILEGES FOR ROLE skillmirror_dev_migrator IN SCHEMA skillmirror GRANT USAGE, SELECT ON SEQUENCES TO skillmirror_dev_app;
```
Use separate test database/roles (`skillmirror_test`, `skillmirror_test_app`, `skillmirror_test_migrator`) if running database-dependent tests. The supplied Alembic environment explicitly guards the development database; do not point it at a test or production database without implementing an intentional migration workflow.

## 3. Configuration
Copy root `.env.example` to `.env` only if `.env` does not already exist. Set `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `JWT_SECRET_KEY` to your own local values. Generate a new signing key locally with `python -c "import secrets; print(secrets.token_urlsafe(48))"`; never share it. For live AI set `COPILOT_PROVIDER=groq`, `GROQ_API_KEY`, `GROQ_MODEL=openai/gpt-oss-20b`. For offline mode use `COPILOT_PROVIDER=local`. For live jobs set `JOB_PROVIDER=adzuna`, `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`; mock mode is available. Review `frontend/.env.example` for frontend settings; never place provider secrets in frontend variables.

## 4. Migrate and seed
From backend with venv activated:
```powershell
$env:SKILLMIRROR_MIGRATION_USER = 'skillmirror_dev_migrator'
$secret = Read-Host 'Migration password' -AsSecureString
$env:SKILLMIRROR_MIGRATION_PASSWORD = [System.Net.NetworkCredential]::new('', $secret).Password
try {
    python -m alembic upgrade head
    if ($LASTEXITCODE -ne 0) { throw 'Migration failed' }
    python -m alembic current
} finally {
    Remove-Item Env:SKILLMIRROR_MIGRATION_PASSWORD -ErrorAction SilentlyContinue
    Remove-Item Env:SKILLMIRROR_MIGRATION_USER -ErrorAction SilentlyContinue
    Remove-Variable secret -ErrorAction SilentlyContinue
}
python -m scripts.seed_careers
```
Expected migration head for this snapshot: `3faecd2ef50e`. Review seed script before rerunning on populated databases.

## 5. Start and verify
From root: `.\start_skillmirror.ps1`. Alternatively launch `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000` inside backend and `npm run dev` inside frontend in separate terminals. Register a local test user and inspect Swagger at http://127.0.0.1:8000/docs. Stop with `.\stop_skillmirror.ps1` or Ctrl+C in manual terminals.

## Troubleshooting
- Database connection: check PostgreSQL service, port 5433, application credentials and schema grants.
- Missing migration credentials: set the two temporary migration variables, not the application role.
- AI unavailable: check configuration and provider quota; local question coverage is limited.
- Port occupied: stop the existing instance before launching another.
- Build: `npm run lint`, `npm run build`; backend: `python -m pytest -q`.

Fresh-machine installation and startup scripts have not yet been exercised against the full repository. Treat this as a reproducibility procedure to validate before publishing.
