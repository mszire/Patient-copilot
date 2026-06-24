from __future__ import annotations

from app.models.schemas import ConversationMessage, ConversationState
from app.services.question_generation import QuestionGenerator


class QuestionGenerationNode:
    def __init__(self, generator: QuestionGenerator):
        self.generator = generator

    def run(self, state: ConversationState) -> ConversationState:
        state.next_question = self.generator.generate(state.missing_facts)
        state.conversation_history.append(ConversationMessage(role="assistant", content=state.next_question))
        return state
