# Implementation checklist and approval gate

> Original planning draft. The [simplified scope](SIMPLE_APP_PLAN.md) and [application README](../README.md) describe the delivered release.

Status: workspace inspected and design drafted. Architecture and product decisions await approval. The following items are pending.

| Phase | Independently testable task | Completion evidence |
|---|---|---|
| 1 | Review the native installation plan. Numerical scoring is deferred beyond launch. Ownership, invite-only enrollment and owner-configured thresholds are confirmed. | Owner-approved decision record and synchronized documents |
| 2 | Bootstrap native PostgreSQL, the Python environment and npm dependencies. Run Alembic and start the API, worker and Vite from PowerShell | Clean startup, upgrade from empty DB, readiness check and frontend build |
| 2 | Implement invitation issuance, redemption, login, rotation, logout and recovery | Pytest covers expired, replayed and revoked tokens plus generic reset response |
| 2 | Implement account forms and protected routes | Vitest checks validation, remember-me, visibility toggle and expiry |
| 3 | Register devices, issue and rotate hashed keys | Invalid key refused and cross-owner access denied |
| 3 | Version limits and compute snapshots | Boundary and missing-band tests, plus verification that deferred scores stay null |
| 3 | Commit readings, jobs and events atomically | Concurrent duplicates, conflicting replays, invalid input and late uploads tested against PostgreSQL |
| 3 | Add simulator and TLS ESP32 sketch | Simulator exercises each abnormal parameter, gaps and duplicates. Sketch separates calibration and retains IDs across transport retries. |
| 4 | Implement summary, date filters, statistics and CSV | Compare fixtures across ranges, timezones and empty windows |
| 4 | Build dashboard, charts and analytics | Component tests cover empty/stale states, current report linkage and date filtering |
| 4 | Connect SSE, notifications and polling fallback | Disconnect, reconnect, replay and user isolation tests |
| 5 | Integrate mock and Groq providers | Valid, malformed, timed-out and throttled responses follow expected state transitions |
| 5 | Implement persistent claims and recovery | Kill a worker mid-job, expire lease and verify one published report |
| 6 | Render PDFs and authorize retrieval | PDF text and visual inspection cover long content, units, provenance and page breaks |
| 6 | Build history, retry, in-app viewer and downloads | Pagination, newest/oldest order, original file stability and retry tested |
| 7 | Finish settings, alert preferences and accessible themes | Profile revisions preserve history. Keyboard and mobile workflows exercised. |
| 7 | Verify security and observability | Ownership matrix, rate limits, cookie settings, redacted logs and session invalidation tested |
| 8 | Document setup, secrets, backup, restore and hardware onboarding | Restore the database backup into a fresh native PostgreSQL database and recover a saved report from the PDF directory backup |
| 8 | Run Playwright through authenticated ingestion to live update and PDF | Assert matching measurement/report IDs, viewer rendering and PDF download |

Use Pytest with real PostgreSQL for transaction and job tests, Vitest with React Testing Library for component interactions and Playwright against the locally running frontend, API and worker with a dedicated native PostgreSQL test database. Run relevant suites after each phase and record actual results here. The final deployment checks require the chosen environment, SMTP delivery and a configured Groq account. Track hardware validation separately from simulator runs.
