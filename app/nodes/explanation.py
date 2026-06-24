from __future__ import annotations

from app.models.schemas import ConversationMessage, ConversationState
from app.services.explanation import ExplanationGenerator


class ExplanationNode:
    def __init__(self, generator: ExplanationGenerator):
        self.generator = generator

    def run(self, state: ConversationState) -> ConversationState:
        state.explanation = self.generator.generate(state)
        state.conversation_history.append(ConversationMessage(role="assistant", content=state.explanation))
        return state
