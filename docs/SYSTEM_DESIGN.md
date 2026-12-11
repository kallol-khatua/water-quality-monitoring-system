# System design proposal

> Original planning draft. The [simplified scope](SIMPLE_APP_PLAN.md) and [application README](../README.md) describe the delivered release.

```mermaid
flowchart LR
  Sensor[ESP32 or simulator] -->|HTTPS and device key| API[FastAPI]
  Browser[React and TypeScript] -->|HTTPS JSON and authenticated SSE| API
  API --> DB[(PostgreSQL)]
  API --> SMTP[SMTP invitation and reset delivery]
  Worker[Python report worker] -->|claim jobs and publish events| DB
  Worker -->|bounded evidence and structured output| Groq[Groq via LangChain]
  Worker -->|ReportLab| Files[(Private PDF directory)]
  API -->|owner-checked file access| Files
```

The local setup targets Windows with PostgreSQL installed as a native service. Install Python dependencies in a project virtual environment and frontend dependencies with npm. Configure a local database, apply Alembic migrations, then start FastAPI, the report worker and the Vite development server. Vite proxies /api to FastAPI so the browser can use one origin. The API and worker share a configured private PDF directory outside the web root. For production, a TLS reverse proxy serves the built frontend and forwards API and SSE requests to FastAPI. A host service manager supervises the API and worker. A storage interface exposes write, read and delete for future S3 support. TanStack Query holds server state. Axios handles access tokens and refresh. An authenticated fetch stream carries SSE with cursor-based reconnect and polling fallback.

## Ingestion

```mermaid
sequenceDiagram
  participant D as Device
  participant A as API
  participant P as PostgreSQL
  participant B as Browser
  D->>A: Key, external ID, timestamp and four values
  A->>P: Resolve device and reference version applicable at measurement time
  A->>P: Transaction with unique reading, snapshot, report, job and events
  P-->>A: Commit or identify previous submission
  A-->>D: Created, identical replay, or conflicting replay
  A-->>B: Committed event with device and measurement IDs
  B->>A: Refetch device-scoped data
```

Propose deduplication by device plus external ID and by device plus sample instant. Equal values at the same instant are replays. Conflicting payloads return 409. A retry preserves the original snapshot. Require an explicit offset, finite numbers, nonnegative TDS and turbidity and pH in [0,14]. Store arrival time separately. If no historical profile applies, record insufficient coverage. Connection transitions and in-app alerts are emitted once per transition by a scheduled check.

## User sessions

```mermaid
sequenceDiagram
  participant B as Browser
  participant A as API
  participant P as PostgreSQL
  B->>A: Email and password
  A->>P: Verify active user and Argon2id hash
  A-->>B: Short-lived JWT and HttpOnly refresh cookie
  B->>A: Access JWT with resource request
  A->>P: Check current user and resource ownership
  B->>A: Refresh cookie with same-origin check
  A->>P: Atomically consume token and issue replacement
  A-->>B: New access JWT and refresh cookie
```

Proposed onboarding uses an operator CLI to issue expiring, email-bound invitations delivered by SMTP. Registration consumes the invitation atomically. Each device has exactly one owner. Remember-me controls refresh-cookie persistence. Production requires TLS, Secure cookies, explicit allowed origins and proxy rate limits. Password resets use hashed expiring single-use tokens, generic request responses and session revocation. API logs carry request IDs, operation, duration and outcome. Worker logs include job ID, retry count, AI latency, usage and rendering duration. Keep payloads and secrets out of logs. Back up the database and private PDF directory together and exercise restore before deployment.
