# System architecture

## Modular monolith
The repository records a modular-monolith architecture decision in `docs/adr/0001-modular-monolith.md`. FastAPI groups routes and services by capability, backed by one PostgreSQL database. React uses feature-based directories and a shared API client with bearer authentication.

```mermaid
flowchart TD
    U[Browser / React] --> A[FastAPI routes]
    A --> Auth[JWT and user dependency]
    A --> S[Domain services]
    S --> DB[(PostgreSQL)]
    S --> L[Local catalogues and question banks]
    S --> G[Groq provider]
    S --> J[Adzuna or mock provider]
    S --> H[GitHub provider]
```

## Code responsibilities
`app/api` routes; `app/schemas` Pydantic contracts; `app/services` business logic; `app/services/providers` external adapters; `app/db` ORM, engine and sessions; `app/data` static catalogues; `migrations` schema changes. Frontend `features` contains pages and API adapters; `components` shared UI; `routes` protected routing; `lib` query client.

## Dynamic question flow
Request → normalize skills → Groq batches → strict structural validation → owner-linked PostgreSQL records → public response without answer keys. Local fallback uses static questions when sufficient. Evaluation retrieves private answer data using question ID, owner and type. Assessment scoring is deterministic; interview feedback can call Groq or use keyword coverage.

## Deployment boundary
Local development uses backend port 8000 and frontend port 5173. Production hosting, TLS, distributed rate limiting and operational monitoring are not established by this release.
