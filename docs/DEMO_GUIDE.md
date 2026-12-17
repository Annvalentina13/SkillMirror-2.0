# Faculty demonstration guide

## Before the demonstration
Start PostgreSQL, verify the root environment configuration privately, start both servers and sign in with a synthetic demo account. Check live Groq and job-provider availability. Prepare a small sample resume without personal information and a public repository example. Have local fallback examples ready.

## Suggested 8–10 minute flow
1. Problem: students need a unified way to connect skills, career goals and preparation.
2. Show dashboard, Career Explorer and a bookmark.
3. Demonstrate skill gap analysis and a learning roadmap.
4. Show a job search and Application Tracker.
5. Generate two custom-skill assessment questions and submit answers.
6. Generate an interview question, answer it and show semantic feedback or clearly identified fallback.
7. Show Career Copilot and Portfolio Analyzer if time permits.
8. Explain React → FastAPI → services → PostgreSQL/provider architecture, answer-key privacy, validation and limitations.

## Evidence to present
290 passing backend tests, successful frontend build/lint, dependency audits and live Groq generation of four questions. Do not describe these as proof of AI accuracy or complete security. Explain that the main contribution is integrated career preparation with explainable feedback and persistent generated questions, not a newly trained model.

## If a provider fails
Use locally supported skills and smaller counts; explain that external availability is not guaranteed. Never reveal keys on screen. End with limitations and future work.
