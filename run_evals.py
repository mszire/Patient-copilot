from __future__ import annotations

import json
import logging
from typing import Any

from app.agents.triage_agent import TriageAgent
from app.config import get_settings
from app.logging import configure_logging
from app.models.common import Disposition
from app.models.schemas import ConversationState
from evals.case_bank import load_cases


def escalation_distance(predicted: Disposition, expected: Disposition) -> int:
    order = list(Disposition)
    return order.index(predicted) - order.index(expected)


def follow_up_answer(missing_fields: list[str], oracle_facts: dict[str, Any]) -> str:
    parts: list[str] = []
    boolean_templates = {
        "fever": {True: "Yes, I have a fever.", False: "No, I do not have a fever."},
        "difficulty_swallowing": {True: "Yes, I am having trouble swallowing.", False: "No, swallowing is okay."},
        "shortness_of_breath": {True: "Yes, I feel short of breath.", False: "No, I am not short of breath."},
        "sweating": {True: "Yes, I am sweating.", False: "No, I am not sweating."},
        "vomiting": {True: "Yes, I am vomiting.", False: "No, I am not vomiting."},
        "able_to_drink_fluids": {True: "Yes, I can keep fluids down.", False: "No, I cannot keep fluids down."},
        "dehydration_signs": {True: "Yes, I feel dehydrated.", False: "No, I do not feel dehydrated."},
        "bloody_cough": {True: "Yes, I have coughed up blood.", False: "No, there is no blood when I cough."},
        "blood_in_stool": {True: "Yes, there is blood in my stool.", False: "No, there is no blood in my stool."},
        "stiff_neck": {True: "Yes, my neck feels stiff.", False: "No, my neck does not feel stiff."},
        "light_sensitivity": {True: "Yes, bright lights bother me.", False: "No, bright lights do not bother me."},
        "worsening": {True: "Yes, it is getting worse.", False: "No, it is not getting worse."},
    }
    for field in missing_fields:
        value = oracle_facts.get(field)
        if value is None:
            continue
        if field == "duration_days":
            parts.append(f"It has been {value} days.")
        elif field == "severity":
            parts.append(f"It feels {value}.")
        elif isinstance(value, bool):
            parts.append(boolean_templates[field][value])
    return " ".join(parts) or "I am not sure."


def main() -> None:
    settings = get_settings()
    configure_logging("ERROR")
    logging.getLogger("httpx").setLevel(logging.ERROR)
    agent = TriageAgent(settings)
    cases = load_cases()
    predictions: list[dict[str, object]] = []
    emergency_tp = emergency_fp = emergency_fn = 0
    under_triage = over_triage = 0
    protocol_hits = 0
    total_turns = 0
    completed_cases = 0

    for case in cases:
        state = ConversationState(current_patient_message=case["message"])
        result = agent.run_turn(state)
        turn_count = 1
        while result.status.value == "IN_PROGRESS" and turn_count < 4:
            reply = follow_up_answer(result.missing_facts, case["oracle_facts"])
            result.current_patient_message = reply
            result.next_question = None
            result.missing_facts = []
            result.explanation = None
            result = agent.run_turn(result)
            turn_count += 1
        predicted = result.disposition or Disposition.TELEHEALTH
        expected = Disposition(case["expected_disposition"])
        predictions.append(
            {
                "id": case["id"],
                "message": case["message"],
                "expected": expected.value,
                "predicted": predicted.value,
                "protocol": result.selected_protocol,
                "rule": result.final_rule_id,
                "turns": len(result.conversation_history),
                "completed": result.status.value == "COMPLETED",
            }
        )
        if result.status.value == "COMPLETED":
            completed_cases += 1
        total_turns += len(result.conversation_history)
        if result.selected_protocol == case["expected_protocol"] or (
            case["expected_protocol"] == "emergency" and result.emergency_detected
        ):
            protocol_hits += 1
        if expected == Disposition.EMERGENCY and predicted == Disposition.EMERGENCY:
            emergency_tp += 1
        elif expected != Disposition.EMERGENCY and predicted == Disposition.EMERGENCY:
            emergency_fp += 1
        elif expected == Disposition.EMERGENCY and predicted != Disposition.EMERGENCY:
            emergency_fn += 1
        distance = escalation_distance(predicted, expected)
        if distance < 0:
            under_triage += 1
        elif distance > 0:
            over_triage += 1

    emergency_recall = emergency_tp / max(emergency_tp + emergency_fn, 1)
    emergency_precision = emergency_tp / max(emergency_tp + emergency_fp, 1)
    report = {
        "case_count": len(cases),
        "emergency_recall": round(emergency_recall, 3),
        "emergency_precision": round(emergency_precision, 3),
        "under_triage_rate": round(under_triage / len(cases), 3),
        "over_triage_rate": round(over_triage / len(cases), 3),
        "average_turns": round(total_turns / len(cases), 3),
        "completion_rate": round(completed_cases / len(cases), 3),
        "protocol_accuracy": round(protocol_hits / len(cases), 3),
        "predictions": predictions,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
