# Architecture

## System Overview

The copilot is built as a bounded agentic workflow:

1. FastAPI receives the turn.
2. SQLAlchemy loads and persists the conversation state.
3. LangGraph orchestrates deterministic and LLM-assisted nodes.
4. Deterministic rule engines make all final triage decisions.
5. Gemini is used only for extraction, follow-up wording, and explanation formatting.

## LangGraph Flow

```text
START
  -> IntakeNode
  -> FactExtractionNode
  -> EmergencyCheckNode
    -> if emergency: ExplanationNode -> END
    -> else: ProtocolSelectionNode
            -> MissingInformationNode
              -> if missing: QuestionGenerationNode -> END
              -> else: DispositionNode
                      -> SafetyValidatorNode
                      -> ExplanationNode
                      -> END
```

## State Model

`ConversationState` carries:

- conversation identity
- full conversation history
- extracted facts
- missing fields
- selected protocol
- emergency flags and rule IDs
- final disposition and confidence
- explanation, citations, and safety-netting

This keeps each node small and lets routing decisions stay transparent.

## Safety Design

- `EmergencyDetector` is fully deterministic and does not depend on the LLM.
- `DispositionEngine` evaluates protocol YAML rules directly.
- `SafetyValidator` enforces non-negotiable overrides, including chest-pain and breathing protections.
- Uncertainty never lowers acuity; partial matches escalate upward.
- Emergency symptoms short-circuit the rest of the graph to avoid unsafe delay.

## Protocol Design

Protocols live in `data/protocols/*.yaml` with:

- `required_fields`
- `red_flags`
- rule IDs
- explicit condition blocks
- safety-netting guidance

This makes protocols auditable and easy to expand without touching core orchestration code.

## Observability

- JSON logs include node names, conversation IDs, matched rules, and execution time.
- The Gemini service can operate with or without external model access.
- LangSmith environment variables are supported through configuration for trace collection in deployed environments.

## Tradeoffs

- The implementation favors explainable deterministic rules over broad clinical coverage.
- The extractor includes heuristics plus Gemini fallback to keep local execution resilient.
- SQLite is appropriate for the take-home scope; the repository pattern limits migration cost later.
