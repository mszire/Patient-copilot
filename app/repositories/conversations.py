from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import ConversationRecord, MessageRecord
from app.models.common import ConversationStatus
from app.models.schemas import ConversationMessage, ConversationState


class ConversationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, state: ConversationState) -> ConversationState:
        record = ConversationRecord(
            id=state.conversation_id,
            status=state.status.value,
            extracted_facts=state.extracted_facts,
            selected_protocol=state.selected_protocol,
            final_disposition=state.disposition.value if state.disposition else None,
            emergency_detected=state.emergency_detected,
            emergency_rule=state.emergency_rule,
            final_rule_id=state.final_rule_id,
            explanation=state.explanation,
            citations=state.citations,
            safety_netting=state.safety_netting,
            confidence=state.confidence,
        )
        self.db.add(record)
        for message in state.conversation_history:
            self.db.add(
                MessageRecord(
                    conversation_id=state.conversation_id,
                    role=message.role,
                    content=message.content,
                    created_at=message.created_at,
                )
            )
        self.db.commit()
        return state

    def get(self, conversation_id: str) -> ConversationState | None:
        record = self.db.get(ConversationRecord, conversation_id)
        if record is None:
            return None
        messages = self.db.scalars(
            select(MessageRecord).where(MessageRecord.conversation_id == conversation_id).order_by(MessageRecord.created_at.asc(), MessageRecord.id.asc())
        ).all()
        return ConversationState(
            conversation_id=record.id,
            conversation_history=[
                ConversationMessage(role=message.role, content=message.content, created_at=message.created_at)
                for message in messages
            ],
            current_patient_message=messages[-1].content if messages else "",
            extracted_facts=record.extracted_facts or {},
            selected_protocol=record.selected_protocol,
            emergency_detected=record.emergency_detected,
            emergency_rule=record.emergency_rule,
            disposition=record.final_disposition,
            confidence=record.confidence,
            explanation=record.explanation,
            citations=record.citations or [],
            safety_netting=record.safety_netting or [],
            final_rule_id=record.final_rule_id,
            status=ConversationStatus(record.status),
        )

    def update(self, state: ConversationState) -> ConversationState:
        record = self.db.get(ConversationRecord, state.conversation_id)
        if record is None:
            raise ValueError(f"Conversation {state.conversation_id} not found")
        record.status = state.status.value
        record.extracted_facts = state.extracted_facts
        record.selected_protocol = state.selected_protocol
        record.final_disposition = state.disposition.value if state.disposition else None
        record.emergency_detected = state.emergency_detected
        record.emergency_rule = state.emergency_rule
        record.final_rule_id = state.final_rule_id
        record.explanation = state.explanation
        record.citations = state.citations
        record.safety_netting = state.safety_netting
        record.confidence = state.confidence

        existing_messages = self.db.scalars(
            select(MessageRecord).where(MessageRecord.conversation_id == state.conversation_id).order_by(MessageRecord.id.asc())
        ).all()
        for message in state.conversation_history[len(existing_messages) :]:
            self.db.add(
                MessageRecord(
                    conversation_id=state.conversation_id,
                    role=message.role,
                    content=message.content,
                    created_at=message.created_at,
                )
            )
        self.db.commit()
        return state
