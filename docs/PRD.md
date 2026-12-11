# Product requirements

> Original planning draft. The [simplified scope](SIMPLE_APP_PLAN.md) and [application README](../README.md) describe the delivered release.

An operator needs to know what an instrument last measured, when it measured it, which observed parameters need attention, and whether the corresponding assessment is ready.

## Workflows and acceptance criteria

| Screen | Operator workflow | Acceptance check |
|---|---|---|
| Account | Redeem an email-bound invitation, sign in, remember session, recover access by email, change password and sign out | Expired access can refresh once. Reset links expire and work once. |
| Overview | Select a device, see its connection state, current local time, last and next expected sample, threshold coverage, four cards and latest five readings | A delayed upload cannot displace a newer sample. Cards include units, ranges, changes, update time and sparklines. Missing history displays an unavailable delta. |
| Trends | Inspect one or more parameters over 24 hours, 7 days, 30 days or custom dates | Units, timestamps, historical limits and gaps remain legible on mobile. |
| Analytics | Compare two ranges for a device, inspect extrema, mean, variation, excursion counts, export CSV | Statistics and CSV use the same server filters as the chart. |
| Reports | Search by identifier, filter by device, dates, parameter threshold status and report status, sort and paginate | Pending and failed states belong to the selected reading. An authorized user can retry failure, view a ready PDF in-app or download it. |
| Settings | Edit identity, timezone, theme, password, device details, interval, use, thresholds and four alert preferences | Threshold changes create new versions. Expected interval affects monitoring. Hardware controls physical sampling. |

The responsive shell includes a collapsible sidebar, profile menu, notification inbox and theme switch. Use keyboard-accessible controls, text with color-coded status, loading skeletons, actionable errors and empty states. Default display timezone is Asia/Kolkata. Simulated devices and measurements carry visible labels.

## Decisions for approval

Launch decisions are invite-only enrollment, one owner per device and monitoring with owner-configured thresholds. Devices start without thresholds. The owner deferred numerical scoring. Show threshold coverage and individual parameter statuses. Defer score trends and any aggregate category that depends on a future scoring policy. Use a native installation. The proposed local setup targets Windows. Production email delivery uses configurable SMTP. Proposed initial alerts appear in the application. Proposed staleness begins one expected interval after the latest sample, while connection status uses last contact. An old buffered upload can restore contact while the dashboard continues to show stale readings.
