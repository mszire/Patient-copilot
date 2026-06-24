from __future__ import annotations

from app.models.common import Disposition
from app.models.schemas import ConversationState, ExplanationPayload
from app.services.gemini import GeminiService


class ExplanationGenerator:
    DISCLAIMER = "This tool provides care-navigation guidance only and is not a diagnosis."

    def __init__(self, gemini_service: GeminiService):
        self.gemini_service = gemini_service

    def generate(self, state: ConversationState) -> str:
        facts_used = state.supporting_facts or [f"{key}={value}" for key, value in state.extracted_facts.items() if value is not None]
        fallback = ExplanationPayload(
            recommendation=state.disposition.value if state.disposition else "UNKNOWN",
            facts_used=facts_used,
            rule_used=state.final_rule_id or "UNKNOWN",
            reasoning=self._fallback_reasoning(state),
            safety_netting=state.safety_netting,
            disclaimer=self.DISCLAIMER,
        )
        prompt = f"""
Generate a concise triage explanation as strict JSON with fields:
recommendation, facts_used, rule_used, reasoning, safety_netting, disclaimer.

Disposition: {state.disposition}
Protocol rule: {state.final_rule_id}
Emergency rule: {state.emergency_rule}
Facts: {state.extracted_facts}
Safety netting: {state.safety_netting}
Do not provide diagnosis or medication advice.
"""
        result = self.gemini_service.generate_structured(
            prompt=prompt,
            schema_model=ExplanationPayload,
            fallback_payload=fallback.model_dump(),
        )
        return (
            f"Recommendation: {result.recommendation}\n\n"
            f"Facts Used:\n- " + "\n- ".join(result.facts_used) + "\n\n"
            f"Rule Used: {result.rule_used}\n\n"
            f"Reasoning: {result.reasoning}\n\n"
            f"Safety-Netting:\n- " + "\n- ".join(result.safety_netting) + "\n\n"
            f"Disclaimer: {result.disclaimer}"
        )

    def _fallback_reasoning(self, state: ConversationState) -> str:
        if state.disposition == Disposition.EMERGENCY:
            return "Emergency escalation was triggered because the reported facts matched an emergency rule."
        if state.selected_protocol is None:
            return "The tool could not confidently map the symptoms to a supported protocol, so it escalated to a safer care level."
        if state.uncertainty_flags:
            return "The protocol did not produce a confident exact match, so the recommendation was escalated conservatively."
        return "The recommendation was produced by deterministic protocol logic and validated against safety overrides."
