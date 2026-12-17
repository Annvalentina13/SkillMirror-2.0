# Security

## Supported scope
Academic/local development release candidate. Do not expose the development server directly to the internet.

## Implemented safeguards
JWT bearer authentication, active-user lookup, password hashing infrastructure, protected routes, separate application and migration database roles, user-scoped generated question lookups, private answer-key serialization, schema validation and provider error handling. Commit `15a5763` records example JWT secret replacement and local signing-key rotation. Verify that any previously exposed credentials have been revoked; rotation does not erase Git history.

## Secret management
Keep actual `.env` files out of Git and release archives. Use distinct strong database passwords and signing keys; keep provider API keys backend-only. Do not log authorization headers or secrets. Review external-provider data handling before sending resumes or answers.

## Remaining risks
Dependency audits are point-in-time checks, not penetration tests. Verify cross-user HTTP access, token expiry, abuse/rate limiting, prompt injection, error disclosure, retention, production TLS and backup procedures before public deployment. No claim of complete security is made.

Report suspected issues privately to the repository maintainer; avoid posting credentials or personal data in public issues.
