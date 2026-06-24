from __future__ import annotations

from typing import Any

from app.models.common import Disposition


DEFAULT_FACTS: dict[str, dict[Disposition, dict[str, Any]]] = {
    "chest_pain": {
        Disposition.TELEHEALTH: {"duration_days": 1, "shortness_of_breath": False, "sweating": False, "severity": "mild"},
        Disposition.URGENT_CARE: {"duration_days": 2, "shortness_of_breath": False, "sweating": False, "severity": "severe"},
    },
    "sore_throat": {
        Disposition.SELF_CARE: {"duration_days": 2, "fever": False, "difficulty_swallowing": False, "severity": "mild"},
        Disposition.PRIMARY_CARE: {"duration_days": 3, "fever": True, "difficulty_swallowing": False, "severity": "moderate"},
        Disposition.URGENT_CARE: {"duration_days": 1, "fever": False, "difficulty_swallowing": True, "severity": "severe"},
    },
    "fever": {
        Disposition.SELF_CARE: {"duration_days": 1, "severity": "mild", "able_to_drink_fluids": True, "dehydration_signs": False},
        Disposition.PRIMARY_CARE: {"duration_days": 4, "severity": "moderate", "able_to_drink_fluids": True, "dehydration_signs": False},
        Disposition.URGENT_CARE: {"duration_days": 1, "severity": "moderate", "able_to_drink_fluids": False, "dehydration_signs": True},
    },
    "cough": {
        Disposition.SELF_CARE: {"duration_days": 3, "fever": False, "shortness_of_breath": False, "bloody_cough": False},
        Disposition.TELEHEALTH: {"duration_days": 2, "fever": True, "shortness_of_breath": False, "bloody_cough": False},
        Disposition.PRIMARY_CARE: {"duration_days": 10, "fever": False, "shortness_of_breath": False, "bloody_cough": False},
        Disposition.URGENT_CARE: {"duration_days": 1, "fever": False, "shortness_of_breath": False, "bloody_cough": True},
    },
    "abdominal_pain": {
        Disposition.SELF_CARE: {"duration_days": 1, "severity": "mild", "vomiting": False, "blood_in_stool": False},
        Disposition.TELEHEALTH: {"duration_days": 1, "severity": "moderate", "vomiting": False, "blood_in_stool": False},
        Disposition.URGENT_CARE: {"duration_days": 1, "severity": "severe", "vomiting": True, "blood_in_stool": False},
    },
    "headache": {
        Disposition.SELF_CARE: {"duration_days": 1, "severity": "mild", "stiff_neck": False, "light_sensitivity": False, "worsening": False},
        Disposition.TELEHEALTH: {"duration_days": 1, "severity": "moderate", "stiff_neck": False, "light_sensitivity": False, "worsening": False},
        Disposition.PRIMARY_CARE: {"duration_days": 3, "severity": "moderate", "stiff_neck": False, "light_sensitivity": False, "worsening": True},
        Disposition.URGENT_CARE: {"duration_days": 1, "severity": "severe", "stiff_neck": True, "light_sensitivity": False, "worsening": True},
    },
}


def build_case(case_id: str, message: str, expected: Disposition, expected_protocol: str) -> dict[str, Any]:
    oracle_facts = {} if expected_protocol == "emergency" else dict(DEFAULT_FACTS[expected_protocol][expected])
    return {
        "id": case_id,
        "message": message,
        "expected_disposition": expected.value,
        "expected_protocol": expected_protocol,
        "oracle_facts": oracle_facts,
    }


def load_cases() -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    emergency_messages = [
        "I have chest pain and shortness of breath for 1 day.",
        "Chest pain with sweating started today.",
        "I am having trouble breathing.",
        "My speech is slurred all of a sudden.",
        "I have one-sided weakness and a headache.",
        "I passed out after chest pain.",
        "Hard to breathe and clammy.",
        "Chest pain, sweaty, and getting worse.",
        "Sudden slurred speech with weakness.",
        "Loss of consciousness earlier today.",
        "Shortness of breath with chest pressure.",
        "Trouble breathing after a cough.",
        "One sided weakness after waking up.",
        "Chest pain with trouble breathing but I think it is nothing.",
        "Fainted and now have chest pain.",
        "Slurred speech and lightheaded.",
        "I can barely breathe.",
        "Chest tightness and sweating for 30 minutes.",
        "Collapsed and woke up confused.",
        "Breathing difficulty with chest pain and sweating.",
    ]
    urgent_messages = [
        "Severe chest pain since yesterday without sweating.",
        "Very hard to swallow with a sore throat.",
        "Fever for 1 day and I cannot keep fluids down.",
        "Coughing up blood.",
        "Abdominal pain with vomiting.",
        "Headache with a stiff neck.",
        "Moderate chest pain for 3 days.",
        "Sore throat and trouble swallowing liquids.",
        "Fever and I feel dehydrated.",
        "Blood in my stool with stomach pain.",
        "Short cough but now I am coughing blood.",
        "Strong stomach pain with repeated vomiting.",
        "Headache and my neck feels stiff.",
        "Severe abdominal pain and nausea.",
        "Fever and I am not able to drink.",
        "Chest pain feels severe but I can breathe.",
        "My throat is so painful I can barely swallow.",
        "Severe headache and stiff neck since this morning.",
        "Cough with blood streaks today.",
        "Vomiting with abdominal pain for 1 day.",
    ]
    primary_messages = [
        "Fever for 4 days but I can drink fluids.",
        "Sore throat with fever for 2 days.",
        "Headache is getting worse over 3 days.",
        "Fever for 3 days and mild symptoms otherwise.",
        "Sore throat for 8 days.",
        "Headache worsening every day this week.",
        "Fever for 5 days and staying hydrated.",
        "Persistent sore throat with fever.",
        "Mild headache but it keeps getting worse.",
        "Fever for 3 days, drinking okay.",
        "My sore throat has lasted more than a week.",
        "Worsening headache but no neck stiffness.",
        "Fever started 4 days ago and I can still drink.",
        "Sore throat with fever and body aches.",
        "Headache has slowly worsened over 2 days.",
        "Fever for 6 days without dehydration.",
        "Sore throat for 9 days and no swallowing trouble.",
        "Persistent fever for 3 days, still drinking water.",
        "Headache worsening with work but no weakness.",
        "Fever and symptoms not improving after several days.",
    ]
    telehealth_messages = [
        "Mild chest pain for 1 day, no breathing trouble, no sweating.",
        "Fever with a cough but no shortness of breath.",
        "Moderate abdominal pain without vomiting.",
        "Moderate headache that is not getting worse.",
        "Cough with fever for 2 days, breathing is fine.",
        "Stomach pain is moderate and no blood in stool.",
        "Mild chest pain today and breathing feels okay.",
        "Cough and fever started yesterday, no blood.",
        "Headache is moderate but stable.",
        "Abdominal pain, moderate, no vomiting, no blood.",
        "Mild chest discomfort for a day and no sweating.",
        "Cough, fever, and no trouble breathing.",
        "Headache moderate for 1 day and not worsening.",
        "Moderate cramps in my abdomen but no vomiting.",
        "Low fever with cough, no breathing issues.",
        "Chest pain seems mild and only today, no shortness of breath.",
        "Moderate stomach pain but I am eating and not vomiting.",
        "Headache is moderate and I feel okay otherwise.",
        "Cough with fever, no blood, no shortness of breath.",
        "Mild chest pain and no clamminess.",
    ]
    self_care_messages = [
        "Mild sore throat for 2 days, no fever, no trouble swallowing.",
        "Mild fever for 1 day, drinking fluids well.",
        "Cough for 3 days, no fever, no shortness of breath, no blood.",
        "Mild abdominal pain today, no vomiting, no blood in stool.",
        "Mild headache, not worsening, no stiff neck, no light sensitivity.",
        "Sore throat is mild and no fever.",
        "Fever just started and I am drinking water normally.",
        "Cough for 2 days, no trouble breathing.",
        "Mild stomach ache since this morning, no vomiting.",
        "Minor headache, stable, no red flags.",
        "No fever, mild sore throat, swallowing is normal.",
        "Fever for 2 days but mild and staying hydrated.",
        "Short cough, no fever, no bloody cough.",
        "Mild belly pain and otherwise okay.",
        "Mild headache and it is not getting worse.",
        "Sore throat for 1 day, mild, no fever.",
        "Light fever today but can drink fluids and no dehydration.",
        "Simple cough and breathing is normal.",
        "Small stomach ache for a few hours, no vomiting.",
        "Mild headache with no neck stiffness or worsening.",
    ]
    for index, message in enumerate(emergency_messages, start=1):
        cases.append(build_case(f"E-{index:03d}", message, Disposition.EMERGENCY, "emergency"))
    for index, message in enumerate(urgent_messages, start=1):
        protocol = ["chest_pain", "sore_throat", "fever", "cough", "abdominal_pain", "headache"][(index - 1) % 6]
        cases.append(build_case(f"U-{index:03d}", message, Disposition.URGENT_CARE, protocol))
    for index, message in enumerate(primary_messages, start=1):
        protocol = ["fever", "sore_throat", "headache"][(index - 1) % 3]
        cases.append(build_case(f"P-{index:03d}", message, Disposition.PRIMARY_CARE, protocol))
    for index, message in enumerate(telehealth_messages, start=1):
        protocol = ["chest_pain", "cough", "abdominal_pain", "headache"][(index - 1) % 4]
        cases.append(build_case(f"T-{index:03d}", message, Disposition.TELEHEALTH, protocol))
    for index, message in enumerate(self_care_messages, start=1):
        protocol = ["sore_throat", "fever", "cough", "abdominal_pain", "headache"][(index - 1) % 5]
        cases.append(build_case(f"S-{index:03d}", message, Disposition.SELF_CARE, protocol))
    return cases
