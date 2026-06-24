from __future__ import annotations

from app.models.schemas import ConversationState
from app.services.fact_extraction import FactExtractor


class FactExtractionNode:
    def __init__(self, extractor: FactExtractor):
        self.extractor = extractor

    def run(self, state: ConversationState) -> ConversationState:
        state.extracted_facts = self.extractor.extract(state.current_patient_message, state.extracted_facts)
        return state
