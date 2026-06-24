from __future__ import annotations

from app.models.schemas import ConversationMessage, ConversationState, utc_now


class IntakeNode:
    def run(self, state: ConversationState) -> ConversationState:
        state.timestamp = utc_now()
        state.conversation_history.append(
            ConversationMessage(role="user", content=state.current_patient_message, created_at=state.timestamp)
        )
        return state
