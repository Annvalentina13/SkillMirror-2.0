# API reference

Base URL for local backend: `http://127.0.0.1:8000`. Interactive OpenAPI: `/docs`; machine-readable schema: `/openapi.json`. Use Swagger as the authoritative contract for exact routes, schemas and status codes. Most feature routes require `Authorization: Bearer <token>`.

## Verified learning endpoints
| Method | Path | Request |
|---|---|---|
| POST | /api/v1/assessments/generate | skills, difficulty, count |
| POST | /api/v1/assessments/evaluate | answers (question ID → option index) |
| POST | /api/v1/interviews/generate | skills, difficulty, count |
| POST | /api/v1/interviews/evaluate | question_id, answer |

Generation example: `{"skills":["Kubernetes"],"difficulty":"beginner","count":2}`. Difficulty: all/beginner/intermediate/advanced; count 1–25. Assessment returns ID, skill, difficulty, prompt, options; interview returns ID, skill, difficulty, prompt. Evaluation returns feedback; interview may additionally include evaluation_mode, semantic_evaluation and overall_score. Option indexes are zero-based. Unknown or unauthorized generated question IDs are rejected; insufficient local generation may return 503. Authentication failure returns 401; invalid payloads return 422.

## Other route groups
See `backend/app/api/{auth,careers,intelligence,learning,opportunities,market,applications,copilot,portfolio}.py` and the live OpenAPI schema for the complete inventory. Exact paths were not independently inspected for all groups in this documentation pass.

## Export current contract
With backend running:
```powershell
Invoke-WebRequest http://127.0.0.1:8000/openapi.json -OutFile skillmirror-openapi.json
```
Keep credentials out of exported examples.
