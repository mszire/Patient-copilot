from __future__ import annotations

from app.models.schemas import ConversationState
from app.services.disposition import ProtocolSelector


class ProtocolSelectionNode:
    def __init__(self, selector: ProtocolSelector):
        self.selector = selector

    def run(self, state: ConversationState) -> ConversationState:
        result = self.selector.select(state.extracted_facts)
        state.selected_protocol = result.protocol_id
        state.uncertainty_flags.extend(result.uncertainty_flags)
        if result.matched_symptoms:
            state.supporting_facts = [f"candidate_protocol={protocol_id}" for protocol_id in result.matched_symptoms]
        return state
