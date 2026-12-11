# Water Quality Monitoring System

Status: the simplified application is implemented. README.md describes the running release. docs/SIMPLE_APP_PLAN.md records its scope. The earlier design documents describe the larger initial proposal.

## Environment

Use native host services for development, testing and deployment. Maintain PowerShell setup instructions for the local Windows environment.

## Engineering rules

- Implement the checklist one testable change at a time. Record commands, results and blockers with each phase.
- Store timezone-aware instants in UTC. Select the latest reading by measured_at. Preserve the original reading when a device misses its expected interval.
- Authorize every device, stream, measurement, notification and file against its owner. Keep secrets and raw credentials out of browser bundles, logs and source control.
- Commit the measurement, assessment snapshot, report stub, job and events atomically. Enforce uniqueness in PostgreSQL.
- Version reference data, scoring and prompts. Keep historical evidence immutable. Isolate simulated readings and label them in the UI.
- Keep AI prose subordinate to stored evidence. Use the mock provider only in explicitly configured development or test environments.
- Keep migrations, OpenAPI, integration examples and operating instructions synchronized. Require passing phase tests before progressing.
