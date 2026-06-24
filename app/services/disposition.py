from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.models.common import DISPOSITION_ORDER, Disposition
from app.models.schemas import ProtocolDefinition, ProtocolRule
from app.services.protocol_loader import ProtocolLoader


@dataclass
class DispositionResult:
    disposition: Disposition | None
    rule_id: str | None
    supporting_facts: list[str]
    confidence: float
    uncertainty_flags: list[str]


@dataclass
class ProtocolSelectionResult:
    protocol_id: str | None
    matched_symptoms: list[str]
    uncertainty_flags: list[str]


def matches_condition(expected: Any, actual: Any) -> bool:
    if isinstance(expected, list):
        return actual in expected
    if isinstance(expected, dict):
        if "min" in expected and (actual is None or actual < expected["min"]):
            return False
        if "max" in expected and (actual is None or actual > expected["max"]):
            return False
        return True
    return expected == actual


class ProtocolSelector:
    PROTOCOL_PRIORITY = {
        "chest_pain": 5,
        "abdominal_pain": 4,
        "headache": 3,
        "fever": 2,
        "cough": 1,
        "sore_throat": 1,
    }
    SYMPTOM_TO_PROTOCOL = {
        "chest pain": "chest_pain",
        "sore throat": "sore_throat",
        "fever": "fever",
        "cough": "cough",
        "abdominal pain": "abdominal_pain",
        "headache": "headache",
    }

    def select(self, facts: dict[str, Any]) -> ProtocolSelectionResult:
        uncertainty_flags: list[str] = []
        primary = (facts.get("primary_symptom") or "").strip().lower()
        if primary in self.SYMPTOM_TO_PROTOCOL:
            protocol_id = self.SYMPTOM_TO_PROTOCOL[primary]
            return ProtocolSelectionResult(protocol_id=protocol_id, matched_symptoms=[protocol_id], uncertainty_flags=[])

        keyword_map = {
            "chest_pain": "chest_pain",
            "sore_throat": "sore_throat",
            "fever": "fever",
            "cough": "cough",
            "abdominal_pain": "abdominal_pain",
            "headache": "headache",
        }
        matched_protocols = [protocol_id for fact_key, protocol_id in keyword_map.items() if facts.get(fact_key) is True]
        if not matched_protocols:
            return ProtocolSelectionResult(protocol_id=None, matched_symptoms=[], uncertainty_flags=["unsupported_or_unclear_symptom"])
        unique_protocols = sorted(set(matched_protocols), key=lambda protocol_id: self.PROTOCOL_PRIORITY[protocol_id], reverse=True)
        if len(unique_protocols) > 1:
            uncertainty_flags.append("multiple_supported_symptoms")
        return ProtocolSelectionResult(protocol_id=unique_protocols[0], matched_symptoms=unique_protocols, uncertainty_flags=uncertainty_flags)


class MissingInformationAnalyzer:
    def missing_fields(self, protocol: ProtocolDefinition, facts: dict[str, Any]) -> list[str]:
        if self._has_exact_match(protocol, facts):
            return []

        candidate_missing_fields: list[str] = []
        for rule in protocol.rules:
            if not self._is_candidate_rule(rule, facts):
                continue
            for field in rule.conditions:
                if facts.get(field) is None and field not in candidate_missing_fields:
                    candidate_missing_fields.append(field)

        if candidate_missing_fields:
            return candidate_missing_fields

        return [field for field in protocol.required_fields if facts.get(field) is None]

    def _has_exact_match(self, protocol: ProtocolDefinition, facts: dict[str, Any]) -> bool:
        for rule in protocol.rules:
            if all(matches_condition(expected, facts.get(field)) for field, expected in rule.conditions.items()):
                return True
        return False

    def _is_candidate_rule(self, rule: ProtocolRule, facts: dict[str, Any]) -> bool:
        for field, expected in rule.conditions.items():
            actual = facts.get(field)
            if actual is None:
                continue
            if not matches_condition(expected, actual):
                return False
        return True


class DispositionEngine:
    def __init__(self, protocol_loader: ProtocolLoader):
        self.protocol_loader = protocol_loader

    def evaluate(self, protocol_id: str, facts: dict[str, Any]) -> DispositionResult:
        protocol = self.protocol_loader.load_protocol(protocol_id)
        for rule in protocol.rules:
            matched_keys = [
                key
                for key, expected in rule.conditions.items()
                if matches_condition(expected, facts.get(key))
            ]
            if len(matched_keys) == len(rule.conditions):
                return DispositionResult(
                    disposition=rule.disposition,
                    rule_id=rule.id,
                    supporting_facts=[f"{key}={facts.get(key)}" for key in matched_keys],
                    confidence=1.0,
                    uncertainty_flags=[],
                )
        return DispositionResult(
            disposition=None,
            rule_id=None,
            supporting_facts=[f"{key}={value}" for key, value in facts.items() if value is not None],
            confidence=0.0,
            uncertainty_flags=["no_rule_matched"],
        )


def escalate_disposition(disposition: Disposition, levels: int = 1) -> Disposition:
    index = DISPOSITION_ORDER.index(disposition)
    return DISPOSITION_ORDER[min(index + levels, len(DISPOSITION_ORDER) - 1)]
