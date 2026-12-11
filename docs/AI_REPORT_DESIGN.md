# Assessment and report design

> Original planning draft. The [simplified scope](SIMPLE_APP_PLAN.md) and [application README](../README.md) describe the delivered release.

## Threshold assessment for launch

Launch uses monitoring-only profiles with owner-configured thresholds. Numerical scoring is deferred. Summarize the assessed parameters and any excursions in plain language. Omit the score and score-derived labels from model inputs and published reports. Display coverage and identify unassessed parameters.

Snapshot bounds, units, provenance, threshold evaluation version and parameter statuses at ingestion. Regulatory profiles require a verified edition, amendments, source and applicable units before activation. Owner-defined operational thresholds carry that attribution. Temperature can be displayed without a regulatory band. These four measurements alone cannot establish microbiological or chemical drinking-water safety.

```mermaid
stateDiagram-v2
  [*] --> Pending
  Pending --> Generating: Worker claims lease
  Generating --> Ready: Valid narrative and private PDF committed
  Generating --> Pending: Transient failure or expired lease
  Generating --> Failed: Retry budget exhausted
  Failed --> Pending: Authorized retry
```

## Evidence and provider contract

Freeze the report input on first claim. Select previous and preceding 24-hour samples by measurement time, scoped to the same device. Store the evidence cutoff so retries use identical context. Compute statistics on the server. Include usage, timestamp, actual values and the immutable assessment. Treat device labels and custom profile descriptions as untrusted data.

Use LangChain with a configurable Groq model and Pydantic validation. Require executive_summary, overall_assessment, parameter_analyses keyed by the four known parameters, historical_analysis, potential_causes, recommendations, further_testing, limitations and conclusion. Reject unknown fields, excessive lengths and missing sections. Keep factual values and parameter status labels in server-rendered evidence fields. Instruct the model to discuss possible causes conditionally, omit numerical restatements and avoid potability claims. Validate output before publication and fail closed on rejected output. Record prompt version, model, token counts and sanitized failure category.

Claim jobs using a short database transaction and SKIP LOCKED. Release the database lock before the provider call. Apply bounded timeouts and exponential backoff with jitter, honoring Retry-After on throttling. Renew leases for active jobs. Write each attempt to a unique private file and publish its key only if the worker still owns the claim. Clean up orphan files. This preserves one visible report per reading across process crashes. The mock provider exercises the same validation and rendering path.

## PDF layout

Use A4 with repeated navy/teal branding, report identifier, device, measurement and generation times, source/version footer, page number and AI disclosure. Flow sections in order through executive summary, measured values and limits table, threshold coverage and parameters requiring attention, four parameter analyses, historical charts and statistics, potential causes, recommendations and further testing, then conclusion and limitations. Escape all narrative before rendering. Repeat table headers and test multi-page content. Keep a report's originally published bytes immutable.
