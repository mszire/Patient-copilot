from __future__ import annotations

from app.models.common import ConversationStatus, Disposition
from app.models.schemas import ConversationState
from app.services.emergency import EmergencyDetector


class EmergencyCheckNode:
    def __init__(self, detector: EmergencyDetector):
        self.detector = detector

    def run(self, state: ConversationState) -> ConversationState:
        match = self.detector.detect(state.extracted_facts)
        if match:
            state.emergency_detected = True
            state.emergency_rule = match.rule_id
            state.disposition = Disposition.EMERGENCY
            state.final_rule_id = match.rule_id
            state.citations = [match.rule_id]
            state.supporting_facts = match.matched_facts
            state.confidence = 1.0
            state.safety_netting = [
                "Seek emergency care immediately or call local emergency services now.",
                "Do not wait for more symptoms before getting urgent in-person help.",
            ]
            state.status = ConversationStatus.COMPLETED
        return state
