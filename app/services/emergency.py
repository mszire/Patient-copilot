from __future__ import annotations

from collections.abc import Callable

from app.models.schemas import EmergencyMatch


RulePredicate = Callable[[dict[str, object]], bool]


class EmergencyRule:
    def __init__(self, rule_id: str, description: str, predicate: RulePredicate, matched_facts: list[str]):
        self.rule_id = rule_id
        self.description = description
        self.predicate = predicate
        self.matched_facts = matched_facts

    def matches(self, facts: dict[str, object]) -> bool:
        return self.predicate(facts)


def is_true(facts: dict[str, object], key: str) -> bool:
    return bool(facts.get(key) is True)


class EmergencyDetector:
    def __init__(self) -> None:
        self.rules = [
            EmergencyRule(
                "ER-001",
                "Chest pain with shortness of breath",
                lambda facts: is_true(facts, "chest_pain") and is_true(facts, "shortness_of_breath"),
                ["chest_pain", "shortness_of_breath"],
            ),
            EmergencyRule(
                "ER-002",
                "Chest pain with sweating",
                lambda facts: is_true(facts, "chest_pain") and is_true(facts, "sweating"),
                ["chest_pain", "sweating"],
            ),
            EmergencyRule(
                "ER-003",
                "Difficulty breathing",
                lambda facts: is_true(facts, "difficulty_breathing") or is_true(facts, "shortness_of_breath"),
                ["difficulty_breathing"],
            ),
            EmergencyRule(
                "ER-004",
                "Slurred speech",
                lambda facts: is_true(facts, "slurred_speech"),
                ["slurred_speech"],
            ),
            EmergencyRule(
                "ER-005",
                "One-sided weakness",
                lambda facts: is_true(facts, "one_sided_weakness"),
                ["one_sided_weakness"],
            ),
            EmergencyRule(
                "ER-006",
                "Loss of consciousness",
                lambda facts: is_true(facts, "loss_of_consciousness"),
                ["loss_of_consciousness"],
            ),
        ]

    def detect(self, facts: dict[str, object]) -> EmergencyMatch | None:
        for rule in self.rules:
            if rule.matches(facts):
                return EmergencyMatch(rule_id=rule.rule_id, matched_facts=rule.matched_facts)
        return None
