# API contract proposal

> Original planning draft. The [simplified scope](SIMPLE_APP_PLAN.md) and [application README](../README.md) describe the delivered release.

Prefix every route with `/api/v1`. JSON responses use `{success,message,data}`. Errors may include field details and a request ID. PDF, SSE and CSV are typed byte streams. List responses contain items, page, page_size and total. Proposed default page size is 25 with a maximum of 100. Date filters use inclusive start and exclusive end, expressed as offset-aware ISO timestamps.

| Resource | Methods and paths | Contract |
|---|---|---|
| Authentication | POST /auth/register, /auth/login, /auth/refresh, /auth/logout, /auth/forgot-password, /auth/reset-password; GET /auth/me | Registration requires an unexpired single-use invitation bound to the submitted email. Login accepts email, password and remember_me. Reset consumes token and new password. |
| Devices | GET and POST /devices; GET and PATCH /devices/{id}; GET /devices/{id}/status; POST /devices/{id}/rotate-api-key | Return plaintext device secret once on create or rotation. Rotation invalidates the previous key. |
| Ingest | POST /measurements/ingest | X-Device-API-Key plus device_identifier, measurement_id, measured_at, tds, ph, turbidity, temperature. Return stored reading and report IDs with 201, or 200 for identical replay. |
| Measurements | GET /measurements, /measurements/latest, /measurements/{id}, /measurements/statistics, /measurements/export | Device and date filters. Statistics include sample count, min/max/mean, standard deviation and threshold counts. Empty aggregates are null. CSV includes units and offset-aware time. |
| Reports | GET /reports, /reports/latest, /reports/{id}, /reports/{id}/pdf, /reports/{id}/download; POST /reports/{id}/retry | Filter by device, time, identifier search, parameter threshold status and generation status. Sort by measured_at and ID. Latest resolves the latest sample first. Retry returns 202 for eligible failed jobs. |
| Dashboard | GET /dashboard/summary, /dashboard/trends, /dashboard/events | Summary contains device state, latest reading with matching report, previous reading and next expected time. Trend samples include historical bounds. Return null for the deferred quality_score and score-derived overall_status. Expose assessed parameter count and individual threshold results. |
| Preferences | GET and PATCH /settings; GET /notifications; PATCH /notifications/{id}/read | Settings include user profile and appearance. Require current password for password or email changes. Device PATCH applies device-specific configuration. |
| Operations | GET /health, /ready | Liveness and dependency readiness. Serve generated OpenAPI and Swagger UI. |

Every user resource requires a bearer token and ownership checks. Device ingestion authenticates independently. Invalid input returns 422, missing credentials 401, inaccessible objects 404, conflicting operations 409 and rate limiting 429. The private PDF routes use inline and attachment dispositions respectively.

SSE carries id, event and JSON data with resource IDs. Events include measurement_received, abnormal_measurement_detected, device_status_changed, report_generation_started, report_generated and report_generation_failed. Support Last-Event-ID, heartbeats and access-token expiry. Polling uses the same authorized read APIs.
