from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.agents.triage_agent import TriageAgent
from app.api.deps import get_agent, settings_dependency
from app.config import Settings
from app.db.session import get_db
from app.models.schemas import (
    ConversationMessageRequest,
    ConversationResponse,
    ConversationState,
    ConversationSummaryResponse,
    HealthResponse,
    StartConversationRequest,
)
from app.repositories.conversations import ConversationRepository

router = APIRouter()


def to_response(state: ConversationState) -> ConversationResponse:
    return ConversationResponse(
        conversation_id=state.conversation_id,
        status=state.status,
        disposition=state.disposition,
        emergency_detected=state.emergency_detected,
        explanation=state.explanation,
        citations=state.citations,
        safety_netting=state.safety_netting,
        next_question=state.next_question,
        extracted_facts=state.extracted_facts,
        missing_facts=state.missing_facts,
        selected_protocol=state.selected_protocol,
        confidence=state.confidence,
    )


@router.post("/conversation/start", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
def start_conversation(
    payload: StartConversationRequest,
    db: Session = Depends(get_db),
    agent: TriageAgent = Depends(get_agent),
) -> ConversationResponse:
    state = ConversationState(current_patient_message=payload.initial_message)
    state = agent.run_turn(state)
    ConversationRepository(db).create(state)
    return to_response(state)


@router.post("/conversation/{conversation_id}/message", response_model=ConversationResponse)
def send_message(
    conversation_id: str,
    payload: ConversationMessageRequest,
    db: Session = Depends(get_db),
    agent: TriageAgent = Depends(get_agent),
) -> ConversationResponse:
    repo = ConversationRepository(db)
    state = repo.get(conversation_id)
    if state is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    state.current_patient_message = payload.message
    state.next_question = None
    state.missing_facts = []
    state.explanation = None
    state = agent.run_turn(state)
    repo.update(state)
    return to_response(state)


@router.get("/conversation/{conversation_id}", response_model=ConversationResponse)
def get_conversation(conversation_id: str, db: Session = Depends(get_db)) -> ConversationResponse:
    state = ConversationRepository(db).get(conversation_id)
    if state is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    return to_response(state)


@router.get("/conversation/{conversation_id}/summary", response_model=ConversationSummaryResponse)
def get_conversation_summary(conversation_id: str, db: Session = Depends(get_db)) -> ConversationSummaryResponse:
    state = ConversationRepository(db).get(conversation_id)
    if state is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    return ConversationSummaryResponse(
        conversation_id=state.conversation_id,
        status=state.status,
        message_count=len(state.conversation_history),
        final_disposition=state.disposition,
        emergency_detected=state.emergency_detected,
        cited_rules=state.citations,
        extracted_facts=state.extracted_facts,
    )


@router.get("/health", response_model=HealthResponse)
def health(settings: Settings = Depends(settings_dependency)) -> HealthResponse:
    return HealthResponse(status="ok", version=settings.app_version)
