# Run the local stack with Aspire and use OpenTelemetry

Use the Aspire AppHost to start PostgreSQL, the API and the Vite console with one local command after prerequisites are installed. Keep the [same-origin development proxy](0017-browser-sessions.md). Use OpenTelemetry for logs, metrics and distributed traces, with the Aspire dashboard for local diagnostics. Production hosting and the production telemetry backend remain open.

## Trade-offs

Aspire adds tooling to learn and maintain. Docker Compose would require separate observability setup, and manual startup would leave developers to coordinate the components. Keep operational diagnostics separate from [durable audit evidence](0021-audit-evidence.md). Exclude credentials and customer identity details from telemetry.

## Acceptance evidence

Start the AppHost with no Krelis services already running. From the console, submit a valid posting through the API and verify the committed Journal in PostgreSQL. Locate that request's trace and correlated API log in the dashboard and verify the posting counter increases. An accessible dashboard alone cannot prove that the console, database or telemetry path works.
