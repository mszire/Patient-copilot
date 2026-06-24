# Decisions

## Assumptions

- This system is a care-navigation assistant, not a diagnostic device.
- The supported symptom space is intentionally narrow and protocol-driven.
- Patient free text may be incomplete, inconsistent, or adversarially minimized.
- Safer escalation is preferred over false reassurance.

## Key Design Choices

- LangGraph was used because the assignment explicitly required an orchestration graph with branching.
- Final triage logic is deterministic to satisfy the safety constraint that LLMs cannot make care decisions.
- Protocols are stored in YAML to separate policy content from code paths.
- Gemini calls are wrapped with strict JSON parsing and deterministic fallbacks so the app stays runnable without external connectivity.
- A dedicated safety validator runs after protocol evaluation to centralize cross-protocol guardrails.

## Scope Cuts

- Protocol depth is intentionally limited to six complaint families from the brief.
- No authentication or PHI encryption layer is included because the assignment emphasized local runnable scope.
- The repository does not claim clinical validation or regulatory readiness.

## Future Work

- Add protocol versioning and approval workflows.
- Add richer temporal reasoning and symptom normalization.
- Improve synthetic evals with multi-turn gold transcripts.
- Add red-team prompts and hallucination-focused regression suites.
- Move to Postgres and async workers for production scale.
