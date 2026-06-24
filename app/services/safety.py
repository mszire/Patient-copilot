from __future__ import annotations

import logging

from app.models.common import DISPOSITION_ORDER, Disposition
from app.services.disposition import escalate_disposition


class SafetyValidator:
    ESCALATION_TRIGGER_FLAGS = {"multiple_supported_symptoms", "no_rule_matched", "unknown_disposition_default"}
    UNCERTAINTY_FLOORS = {
        "chest_pain": Disposition.URGENT_CARE,
        "abdominal_pain": Disposition.TELEHEALTH,
        "headache": Disposition.TELEHEALTH,
        "fever": Disposition.TELEHEALTH,
        "cough": Disposition.SELF_CARE,
        "sore_throat": Disposition.SELF_CARE,
    }

    def __init__(self, logger: logging.Logger | None = None):
        self.logger = logger or logging.getLogger(__name__)

    def validate(
        self,
        disposition: Disposition,
        facts: dict[str, object],
        emergency_detected: bool,
        selected_protocol: str | None = None,
        uncertainty_flags: list[str] | None = None,
    ) -> tuple[Disposition, list[str]]:
        reasons: list[str] = []
        uncertainty_flags = uncertainty_flags or []
        final = disposition

        if facts.get("chest_pain") is True and final == Disposition.SELF_CARE:
            final = Disposition.URGENT_CARE
            reasons.append("Chest pain cannot result in SELF_CARE.")
        if (facts.get("difficulty_breathing") is True or facts.get("shortness_of_breath") is True) and final == Disposition.SELF_CARE:
            final = Disposition.URGENT_CARE
            reasons.append("Breathing symptoms cannot result in SELF_CARE.")
        if emergency_detected and final != Disposition.EMERGENCY:
            final = Disposition.EMERGENCY
            reasons.append("Emergency symptoms override lower-acuity recommendations.")
        if selected_protocol is None and not emergency_detected:
            if final != Disposition.URGENT_CARE:
                final = Disposition.URGENT_CARE
                reasons.append("Unsupported or unclear symptom routing defaults to URGENT_CARE.")
        triggered_uncertainty = self.ESCALATION_TRIGGER_FLAGS.intersection(uncertainty_flags)
        floor = self.UNCERTAINTY_FLOORS.get(selected_protocol or "")
        if triggered_uncertainty and floor and DISPOSITION_ORDER.index(final) < DISPOSITION_ORDER.index(floor):
            final = floor
            reasons.append(f"{selected_protocol} uncertainty floor raised the recommendation to {floor.value}.")
        if triggered_uncertainty:
            escalated = escalate_disposition(final)
            if escalated != final:
                reasons.append("Uncertainty triggered one-level escalation.")
                final = escalated

        if reasons:
            self.logger.warning("safety_override", extra={"extra": {"reasons": reasons, "final_disposition": final}})
        return final, reasons
