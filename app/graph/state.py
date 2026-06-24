from __future__ import annotations

from datetime import datetime
from typing import Any, TypedDict


class GraphState(TypedDict):
    conversation_id: str
    conversation_history: list[dict[str, Any]]
    current_patient_message: str
    extracted_facts: dict[str, Any]
    missing_facts: list[str]
    selected_protocol: str | None
    emergency_detected: bool
    emergency_rule: str | None
    disposition: str | None
    confidence: float
    explanation: str | None
    citations: list[str]
    safety_netting: list[str]
    timestamp: datetime
    final_rule_id: str | None
    supporting_facts: list[str]
    next_question: str | None
    status: str
    protocol_rule_id: str | None
    uncertainty_flags: list[str]
