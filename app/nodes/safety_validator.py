from __future__ import annotations

from app.models.common import Disposition
from app.models.schemas import ConversationState
from app.services.safety import SafetyValidator


class SafetyValidatorNode:
    def __init__(self, validator: SafetyValidator):
        self.validator = validator

    def run(self, state: ConversationState) -> ConversationState:
        if state.disposition is None:
            if state.selected_protocol is None:
                state.disposition = Disposition.URGENT_CARE
            else:
                state.disposition = Disposition.PRIMARY_CARE
                state.uncertainty_flags.append("unknown_disposition_default")
        disposition, overrides = self.validator.validate(
            disposition=state.disposition,
            facts=state.extracted_facts,
            emergency_detected=state.emergency_detected,
            selected_protocol=state.selected_protocol,
            uncertainty_flags=state.uncertainty_flags,
        )
        state.disposition = disposition
        if overrides:
            state.supporting_facts.extend(overrides)
            if not state.citations:
                state.citations = ["SAFE-001"]
        return state
