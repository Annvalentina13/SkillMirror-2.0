# Validation report — 17 December 2026

Snapshot: `1a72f06` (inventory shows clean Git status). Evidence: supplied terminal outputs and project inventory; not a new independent test run.

| Check | Result | Evidence scope |
|---|---|---|
| Backend pytest | 290 passed in 6.18 s | Final terminal output |
| pip check | No broken requirements | Final terminal output |
| Frontend lint | 0 warnings, 0 errors; 47 files | Terminal output |
| Frontend build | Passed in 2.42 s; 3216 modules | Terminal output |
| npm audit | 0 vulnerabilities reported | Point-in-time audit |
| pip-audit | No known vulnerabilities found | Point-in-time audit |
| Groq assessment generation | 2/2 beginner Kubernetes questions | Live service smoke test |
| Groq interview generation | 2/2 beginner Kubernetes questions | Live service smoke test |
| Migration | 3faecd2ef50e applied; no new operations | Terminal output |
| Table/CRUD permissions | Verified for application role | Terminal output |
| Semantic discrimination | Reported completed | Exact scores not supplied |
| Persistence / ownership script | Committed; reported completed | Execution output not supplied |
| Manual frontend acceptance | Reported completed | Individual results not supplied |
| Fresh install / startup scripts | Pending | New deliverables |
| Full restart and HTTP cross-user isolation | Pending evidence | Separate tests needed |

Largest reported JS chunk: 419.66 kB (133.02 kB gzip). These measurements are environment-specific, not latency benchmarks.

## Reproduce
Backend: `python -m pytest -q`, `python -m pip check`, `python -m scripts.verify_generated_questions` (development database only), `python -m pip_audit` (install audit tool separately). Frontend: `npm run lint`, `npm run build`, `npm audit`. Record output and date. Do not mark pending checks passed without evidence.
