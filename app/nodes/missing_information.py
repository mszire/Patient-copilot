from __future__ import annotations

from app.models.schemas import ConversationState
from app.services.disposition import MissingInformationAnalyzer
from app.services.protocol_loader import ProtocolLoader


class MissingInformationNode:
    def __init__(self, analyzer: MissingInformationAnalyzer, protocol_loader: ProtocolLoader):
        self.analyzer = analyzer
        self.protocol_loader = protocol_loader

    def run(self, state: ConversationState) -> ConversationState:
        if not state.selected_protocol:
            user_turns = sum(1 for message in state.conversation_history if message.role == "user")
            if user_turns <= 1:
                state.missing_facts = ["primary_symptom"]
                state.safety_netting = [
                    "Seek urgent in-person care if symptoms worsen, you feel short of breath, or you feel unsafe waiting.",
                ]
            else:
                state.missing_facts = []
            return state
        protocol = self.protocol_loader.load_protocol(state.selected_protocol)
        state.safety_netting = protocol.safety_netting
        state.missing_facts = self.analyzer.missing_fields(protocol, state.extracted_facts)
        return state
