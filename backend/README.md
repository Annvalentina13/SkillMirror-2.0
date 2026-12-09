# SkillMirror 2.0 — Milestone 4 backend patch

Copy the `app` and `tests` directories into the existing backend by merging directories, not replacing them. All supplied Python files are new. Install `requirements-milestone4.txt`; merge its dependency constraints into the existing requirements file. Register `app.api.intelligence.router` in `app/api/v1/router.py` (or wherever the existing careers router is registered) with the same API prefix as careers. The new router has no version prefix. It assumes `app.api.dependencies.CurrentUser` is an Annotated FastAPI authentication dependency, as reported in the earlier project context. Verify this before registration.

Run `python -m pytest -q` from backend. The 16 included service tests passed in the isolated build environment. Existing application, database, JWT and real API integration were not available for verification in this environment.

Endpoints relative to `/api/v1`: POST `/skills/extract`, `/skills/gap`, `/resumes/evaluate`, `/resumes/upload`. Upload uses multipart fields `file` and optional comma-separated `target_skills`. Supply required skills from the existing career detail response. No new persistence or migrations; no external service calls. Existing frontend is not modified.

Limitations: starter taxonomy, lexical matching, no negation/proficiency inference, heuristic headings, no OCR, no ATS compatibility claim. File size checks are not a substitute for production proxy limits or sandboxed parsing.
