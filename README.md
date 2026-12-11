# Current · Water Quality Monitoring System

An invite-only React and TypeScript application with FastAPI, PostgreSQL and Groq. The first manual refresh fetches four sensor parameters and starts hourly acquisition. A later manual refresh fetches immediately and restarts the hour. The service keeps working while the browser is closed. Report History shows saved assessments with separate measurement and generation timestamps (Asia/Kolkata).

## Local Windows setup

Install Python 3.11 or newer, Node.js 22.12 or newer, and native PostgreSQL. From the project directory, create a dedicated PostgreSQL database and login. For example, in SQL Shell (psql) as a database administrator:

```sql
CREATE ROLE current_app LOGIN;
\password current_app
CREATE DATABASE current_monitor OWNER current_app;
```

Copy `.env.example` to `.env`. Set DATABASE_URL to your database connection string, for example `postgresql://current_app:URL_ENCODED_PASSWORD@127.0.0.1:5432/current_monitor`. Generate a JWT secret with `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Put it in JWT_SECRET. Set GROQ_API_KEY to your own Groq API key, and GROQ_MODEL to a chat model available to your account that supports JSON output. Keep this file private.

```powershell
.\start.ps1
```

The script installs dependencies in a project virtual environment, builds React, initializes the schema and serves the app at **http://127.0.0.1:8000**. Start it from a normal PowerShell window and leave it running. In a second PowerShell window in this directory, issue an invitation for your email:

```powershell
.\.venv\Scripts\python.exe -m backend.cli invite operator@example.com
```

Open the app, choose **Have an invitation? Activate account**, enter that email, the invitation code and a password of at least 12 characters. Each invitation can be redeemed once within 24 hours. For subsequent starts with dependencies already installed, run `.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000`.

## Sensor and report workflow

With SENSOR_URL empty, the backend makes an actual HTTP GET to the bundled simulator. It returns a labeled simulated sample with a stable ID per minute. The dashboard updates after a fetch and checks for background report completion every four seconds. Without a Groq key, readings still work and the report displays a configuration error. Set the key, restart FastAPI and click **Retry report**. History contains successfully generated reports. The app never substitutes simulated measurements when a configured hardware endpoint fails.

To connect hardware, set SENSOR_URL to the trusted endpoint, set SENSOR_OWNER_EMAIL to its invited owner, and set SENSOR_BEARER_TOKEN if required. Restart the server. The endpoint must return JSON like this:

```json
{"sample_id":"station-1-20261211T053000Z","measured_at":"2026-12-11T05:30:00Z","tds":320.5,"ph":7.2,"turbidity":2.4,"temperature":24.8}
```

Use mg/L, pH, NTU and degrees Celsius respectively. Supply a timezone-aware measurement time. If sample_id is absent, measurement time identifies the sample. Replays reuse the stored reading and report. An overdue schedule fetches the latest available sample once on restart. The worker stores retries in PostgreSQL and automatically retries transient provider failures up to three attempts. Report generation uses a database row lock to prevent simultaneous publication of the same report.

## Development and verification

For hot reload, run the API at port 8000 and use `npm run dev` in frontend. Vite proxies API requests to FastAPI. API documentation is at `/docs`. The backend reads its environment from the project root. PostgreSQL timestamps retain absolute measurement and generation instants.

Use a **dedicated empty test database**. Tests run the worker against pending items and change schedules in this database.

```powershell
$env:TEST_DATABASE_URL = 'postgresql://current_app:URL_ENCODED_PASSWORD@127.0.0.1:5432/current_test'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Tests cover invitations, session rotation and logout, ownership checks, replayed samples, scheduling, late data, provider failure and retry, structured report validation and immutable report retrieval. The test provider response is mocked. The normal application calls Groq directly. Numerical quality scoring is deferred. Reports describe the four readings and cannot establish drinking-water safety.

Local defaults bind to loopback. For hosted use, configure TLS, COOKIE_SECURE=true, sign-in rate limiting at the reverse proxy, database backups and service supervision. Use the same origin for the frontend and API.


### Browser workflow test

Build the frontend first. In a dedicated test environment with TEST_DATABASE_URL and JWT_SECRET set, run `python -m tests.browser_server` from the project root. In a second terminal with the same test database setting, run `node tests/workflow.mjs` from frontend. The test uses locally installed Chrome (or the executable specified by CHROME_PATH), a real simulator REST request and a test-only provider fixture. It checks enrollment, manual refresh, report generation, history, session restoration, logout and mobile sign-in. Stop the test server when finished. Its generated accounts and readings are isolated to the test database.