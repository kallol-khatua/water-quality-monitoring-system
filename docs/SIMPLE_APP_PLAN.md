# Water monitoring application

This proposal supersedes the earlier phase checklist for the simplified application. It assumes Manual Refresh fetches immediately and starts a backend schedule for that sensor. Each later manual fetch restarts the one-hour interval. Implemented with the bundled REST simulator. README.md defines the sensor response contract and local setup.

## Dashboard workflow

1. On opening the React dashboard, load the latest saved reading and its report. Show an empty state before the first reading.
2. Manual Refresh calls FastAPI. FastAPI requests the latest sample from a configured sensor REST URL and validates TDS, pH, turbidity, temperature and measurement time.
3. Store each distinct sample in PostgreSQL. Send its saved values to Groq and store the returned report against the sample ID. Show generation progress and an inline report. An identical sample reuses its existing report.
4. Persist the next fetch time. A scheduler in the running backend checks for due work even when the browser is closed. Serialize manual and scheduled fetches for each sensor.
5. The open dashboard polls FastAPI for updates. A sensor outage retains the last successful reading with its timestamp. A Groq error leaves the new reading visible with a report retry action.

## Login and access

The application has three routes: /login, /dashboard and /history. Invite-only users sign in with email and password. FastAPI verifies the password hash and returns a short-lived JWT access token. React keeps the token in memory and restores sessions through a rotating HttpOnly refresh cookie. On logout, revoke the refresh session and clear client state. After sign-in, return users to the protected page they requested.

FastAPI validates access tokens and enforces device ownership on refresh, readings, report lists and report detail requests. Scheduled acquisition runs independently of a browser login.

## Report history

Show previously generated reports newest generation time first, with pagination. Each row identifies the sensor and labels both the measurement time and report generation time in the user's timezone (default Asia/Kolkata). Opening a row loads the stored report and original four readings by report ID. Revisiting history makes no sensor or Groq request. Provide loading, empty and error states and a link back to the dashboard.

GET /api/v1/reports returns the signed-in owner's paginated report summaries. GET /api/v1/reports/{id} returns the authorized report detail. Store timestamps in UTC and use report ID as a stable tie-breaker for pagination.

## Interfaces and implementation order

| Step | Deliverable | Verification |
|---|---|---|
| 1 | Native PostgreSQL setup, readings, reports and refresh schedule | Duplicate sample IDs produce a single reading and report record |
| 1b | Invite-only accounts, JWT sessions, login page and protected routes | Check invalid login, expired access token, session refresh, logout and cross-owner denial |
| 2 | FastAPI sensor client, manual refresh and hourly scheduling | Immediate fetch, one-hour trigger, concurrent clicks, timeout and restart |
| 3 | Server-side Groq integration and report lookup by reading ID | Delayed or failed generation never displays a previous report for a new reading |
| 4 | React dashboard with four parameter values, units, timestamps, refresh control and inline report | Click through a refresh and observe the matching report, including loading and failure states |
| 5 | Paginated report history and stored report detail | Sign in, generate two reports, reopen the older one and verify its timestamps, readings and text. Verify another owner cannot list or open it. |

Configure the sensor URL, sensor credential if required, database connection, Groq model and Groq API key on the backend. Use the measurement timestamp or a stable sensor sample identifier for deduplication. If the sensor supplies neither, confirm how to distinguish a new sample from a repeated response. Scope the first implementation to login, dashboard and report history. Numeric scoring is deferred.
