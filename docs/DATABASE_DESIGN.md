# Database design

> Original planning draft. The [simplified scope](SIMPLE_APP_PLAN.md) and [application README](../README.md) describe the delivered release.

```mermaid
erDiagram
  USERS ||--o{ DEVICES : owns
  USERS o|--o{ INVITATIONS : redeems
  USERS ||--o{ REFRESH_TOKENS : authenticates
  USERS ||--o{ PASSWORD_RESET_TOKENS : recovers
  USERS ||--o{ NOTIFICATIONS : receives
  DEVICES ||--o{ DEVICE_PROFILE_ASSIGNMENTS : configures
  REFERENCE_PROFILES ||--o{ DEVICE_PROFILE_ASSIGNMENTS : applies
  REFERENCE_PROFILES ||--o{ PARAMETER_THRESHOLDS : defines
  DEVICES ||--o{ WATER_MEASUREMENTS : produces
  REFERENCE_PROFILES o|--o{ WATER_MEASUREMENTS : evaluates
  WATER_MEASUREMENTS ||--|| WATER_QUALITY_REPORTS : documents
  WATER_MEASUREMENTS ||--|| REPORT_GENERATION_JOBS : queues
  USERS ||--o{ AUDIT_LOGS : acts
  USERS ||--o{ STREAM_EVENTS : subscribes
```

Use UUID primary keys and timestamptz throughout. Stream events also receive a replay cursor. Serialize per-owner event publication so cursor order matches commit order. Preserve foreign keys on historical evidence. Index measurement (device_id, measured_at DESC), jobs (status, next_retry_at), events (user_id, cursor) and unread notifications. Make normalized email, device identifier, report identifier, token hashes and each report/job measurement_id unique.

Invitations hold a unique token digest, normalized recipient email, expiry and redemption time. Lock and consume an invitation in the same transaction as account creation. Users hold role, activation, profile, theme and alert preferences. Devices store API-key digest, simulation flag, expected interval, location, usage, last contact and status. Each immutable profile version holds provenance, effective assignments, acceptable and permissible bands and units. Reject crossed bounds and overlapping device assignments. Distinguish an open-ended bound from an unconfigured parameter.

Store all four mandatory values, external ID, measured and received times, simulated origin, nullable quality_score and overall_status fields reserved for a future policy, and JSONB evidence snapshot on each reading. Enforce both ingestion uniqueness rules and basic numeric constraints in migrations. Extend parameters through a registry and an explicit schema migration.

Reports retain model, prompt version, prose JSON, executive summary, token counts, generation times, retry/error state and private object key. Jobs hold attempts, retry time, lease expiration and claim token. Notifications and audit records include relevant device and measurement references. Record settings and key rotations with sanitized metadata. Index and periodically expire reset tokens, refresh tokens and replay events. A stale replay cursor triggers a full dashboard refetch.
