from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator

from app.models.common import ConversationStatus, Disposition


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class MessageRole(str):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ConversationMessage(BaseModel):
    role: str
    content: str
    created_at: datetime = Field(default_factory=utc_now)


class ConversationState(BaseModel):
    conversation_id: str = Field(default_factory=lambda: str(uuid4()))
    conversation_history: list[ConversationMessage] = Field(default_factory=list)
    current_patient_message: str = ""
    extracted_facts: dict[str, Any] = Field(default_factory=dict)
    missing_facts: list[str] = Field(default_factory=list)
    selected_protocol: str | None = None
    emergency_detected: bool = False
    emergency_rule: str | None = None
    disposition: Disposition | None = None
    confidence: float = 0.0
    explanation: str | None = None
    citations: list[str] = Field(default_factory=list)
    safety_netting: list[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=utc_now)
    final_rule_id: str | None = None
    supporting_facts: list[str] = Field(default_factory=list)
    next_question: str | None = None
    status: ConversationStatus = ConversationStatus.IN_PROGRESS
    protocol_rule_id: str | None = None
    uncertainty_flags: list[str] = Field(default_factory=list)


class StartConversationRequest(BaseModel):
    initial_message: str = Field(min_length=1)


class ConversationMessageRequest(BaseModel):
    message: str = Field(min_length=1)


class ConversationResponse(BaseModel):
    conversation_id: str
    status: ConversationStatus
    disposition: Disposition | None
    emergency_detected: bool
    explanation: str | None
    citations: list[str]
    safety_netting: list[str]
    next_question: str | None
    extracted_facts: dict[str, Any]
    missing_facts: list[str]
    selected_protocol: str | None
    confidence: float


class ConversationSummaryResponse(BaseModel):
    conversation_id: str
    status: ConversationStatus
    message_count: int
    final_disposition: Disposition | None
    emergency_detected: bool
    cited_rules: list[str]
    extracted_facts: dict[str, Any]


class HealthResponse(BaseModel):
    status: str
    version: str


class EmergencyMatch(BaseModel):
    rule_id: str
    matched_facts: list[str]
    recommendation: Disposition = Disposition.EMERGENCY


class ProtocolRule(BaseModel):
    id: str
    conditions: dict[str, Any]
    disposition: Disposition


class ProtocolDefinition(BaseModel):
    id: str
    symptom: str
    required_fields: list[str]
    red_flags: list[str] = Field(default_factory=list)
    rules: list[ProtocolRule]
    safety_netting: list[str]


class ExtractionResult(BaseModel):
    primary_symptom: str | None = None
    duration_days: int | None = None
    fever: bool | None = None
    shortness_of_breath: bool | None = None
    chest_pain: bool | None = None
    difficulty_swallowing: bool | None = None
    severity: str | None = None
    sweating: bool | None = None
    difficulty_breathing: bool | None = None
    slurred_speech: bool | None = None
    one_sided_weakness: bool | None = None
    loss_of_consciousness: bool | None = None
    cough: bool | None = None
    abdominal_pain: bool | None = None
    headache: bool | None = None
    sore_throat: bool | None = None
    age_years: int | None = None
    vomiting: bool | None = None
    able_to_drink_fluids: bool | None = None
    dehydration_signs: bool | None = None
    bloody_cough: bool | None = None
    pregnancy: bool | None = None
    blood_in_stool: bool | None = None
    urinary_symptoms: bool | None = None
    stiff_neck: bool | None = None
    light_sensitivity: bool | None = None
    worsening: bool | None = None

    @field_validator("*", mode="before")
    @classmethod
    def empty_strings_to_none(cls, value: Any) -> Any:
        if value == "":
            return None
        return value


class QuestionGenerationResult(BaseModel):
    question: str


class ExplanationPayload(BaseModel):
    recommendation: str
    facts_used: list[str]
    rule_used: str
    reasoning: str
    safety_netting: list[str]
    disclaimer: str
