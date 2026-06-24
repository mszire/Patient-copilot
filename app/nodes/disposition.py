from __future__ import annotations

from app.models.common import ConversationStatus
from app.models.schemas import ConversationState
from app.services.disposition import DispositionEngine


class DispositionNode:
    def __init__(self, engine: DispositionEngine):
        self.engine = engine

    def run(self, state: ConversationState) -> ConversationState:
        if not state.selected_protocol:
            state.uncertainty_flags.append("protocol_not_selected")
            state.status = ConversationStatus.COMPLETED
            return state
        result = self.engine.evaluate(state.selected_protocol, state.extracted_facts)
        state.disposition = result.disposition
        state.protocol_rule_id = result.rule_id
        state.final_rule_id = result.rule_id
        state.citations = [rule_id for rule_id in [result.rule_id] if rule_id]
        state.supporting_facts = result.supporting_facts
        state.confidence = result.confidence
        state.uncertainty_flags.extend(result.uncertainty_flags)
        state.status = ConversationStatus.COMPLETED
        return state
