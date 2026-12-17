# SkillMirror 2.0 — proposed v1.0.0 Academic Edition

Release candidate dated 17 December 2026. Source snapshot 1a72f06, before documentation packaging. Includes career intelligence, learning, employment tracking, AI Copilot, portfolio analysis and dynamic learning labs.

Verified evidence: 290 automated backend tests, successful frontend build/lint, clean point-in-time dependency audits, live Groq generation and applied database migration. See validation report for pending evidence and limitations.

Install using the installation guide. Existing installations should back up their database and review migration status. The source release must exclude credentials, user data, local virtual environments and dependency caches. This package does not contain the application source itself. Complete a fresh-install smoke test and review pending checks before tagging a final release. Application metadata versions in the inventory differ from the proposed release tag; align intentionally if desired.

## v1.0.1 Automation Patch

This patch corrects Windows process lifecycle management,
including JSON deserialization, child process termination,
and application port cleanup.

No major application features have changed.
