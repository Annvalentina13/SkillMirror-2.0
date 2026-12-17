# SkillMirror 2.0

AI-powered career intelligence and professional preparation platform. Academic and portfolio edition; proposed release v1.0.0.

## Overview
SkillMirror connects career discovery, skill analysis, learning and employment preparation in a single authenticated workspace. It is a modular monolith, not a trained proprietary AI model or a validated hiring system.

## Modules
- Dashboard and user profiles
- Career Explorer and bookmarks
- Skill Intelligence and Resume Studio
- Curriculum Lab and Learning Roadmap
- Opportunity Hub, Market Intelligence and Application Tracker
- Skill Assessment Lab and Interview Lab
- AI Career Copilot and GitHub Portfolio Analyzer

## Stack
React, TypeScript, Tailwind CSS, Vite, TanStack Query and Axios; Python, FastAPI, SQLAlchemy, PostgreSQL, Alembic and Pydantic; Groq (openai/gpt-oss-20b), Adzuna and GitHub integrations.

## Quick start
Follow [installation](docs/INSTALLATION.md) to provision the database, configure credentials, install dependencies and run migrations. On Windows, run ` .\start_skillmirror.ps1` from the repository root. Open http://127.0.0.1:5173; API documentation is at http://127.0.0.1:8000/docs. Use `.\stop_skillmirror.ps1` to stop the processes started by that script.

## Evidence
290 backend tests passed in 6.18 seconds; frontend build and lint passed; dependency audits found no known vulnerabilities at the time of testing. Live Groq generation returned two assessment and two interview questions. See [validation report](docs/VALIDATION_REPORT.md) for scope and outstanding evidence.

## Documentation
[User guide](docs/USER_GUIDE.md) · [Architecture](docs/SYSTEM_ARCHITECTURE.md) · [API](docs/API_REFERENCE.md) · [AI methodology](docs/AI_METHODOLOGY.md) · [Database](docs/DATABASE_DESIGN.md) · [Limitations](docs/LIMITATIONS.md) · [Demo](docs/DEMO_GUIDE.md) · [Security](SECURITY.md) · [Release notes](RELEASE_NOTES.md)

## Repository layout
`backend/app` application; `backend/tests` regression tests; `backend/migrations` database revisions; `backend/scripts` utilities; `frontend/src` UI; `docs/adr` architecture decisions.

Do not commit `.env`, credentials, personal resumes or database dumps. No license is asserted by this documentation package.
