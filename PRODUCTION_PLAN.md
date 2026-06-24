# Production Plan

## Scaling

- Replace SQLite with Postgres and enable migrations via Alembic.
- Move conversation execution to async workers for high-concurrency deployments.
- Cache protocol definitions and compile rule predicates at startup.
- Introduce rate limiting and admission control around the model-assisted nodes.

## Cost

- Keep deterministic logic on the hot path so model usage is limited to extraction, questions, and explanations.
- Prefer the smallest Gemini model that maintains extraction quality.
- Add response caching for repeated follow-up prompts and explanation templates.

## Monitoring

- Ship structured logs to a centralized store.
- Capture LangSmith traces for graph-level debugging and latency analysis.
- Alert on emergency recall regressions, safety overrides, and protocol-miss spikes.
- Add dashboards for disposition distribution, average turns, and fallback frequency.

## Privacy

- Minimize stored payloads and define retention windows.
- Encrypt data at rest and in transit in any hosted deployment.
- Add configurable redaction for logs and traces before handling real patient data.

## Security

- Add authentication, authorization, and audit logs.
- Store API keys in a secrets manager.
- Add request validation, abuse controls, and dependency scanning in CI.

## Compliance

- Treat the current repository as a prototype, not a regulated medical workflow.
- Perform legal, privacy, and clinical review before any patient-facing deployment.
- Add policy management, versioned approvals, and change control for clinical content.

## Future Improvements

- Expand protocol breadth with clinician-reviewed content.
- Add multilingual extraction and explanation paths.
- Add human-in-the-loop escalation workflows.
- Add offline replay tooling for incident review and quality audits.
