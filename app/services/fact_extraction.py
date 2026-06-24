from __future__ import annotations

import re
from typing import Any

from app.models.schemas import ExtractionResult
from app.services.gemini import GeminiService


SYMPTOM_PRIORITIES = {
    "chest pain": 6,
    "abdominal pain": 5,
    "headache": 4,
    "sore throat": 3,
    "cough": 2,
    "fever": 1,
}


def contains_phrase(text: str, phrase: str) -> bool:
    pattern = r"\b" + re.escape(phrase).replace(r"\ ", r"\s+") + r"\b"
    return re.search(pattern, text) is not None


def parse_yes_no(text: str, truthy: list[str], falsy: list[str]) -> bool | None:
    lowered = text.lower()
    if any(contains_phrase(lowered, token) for token in falsy):
        return False
    if any(contains_phrase(lowered, token) for token in truthy):
        return True
    return None


class FactExtractor:
    def __init__(self, gemini_service: GeminiService):
        self.gemini_service = gemini_service

    def extract(self, message: str, existing_facts: dict[str, Any]) -> dict[str, Any]:
        heuristic = self._heuristic_extract(message)
        prompt = f"""
Extract symptom facts from the patient message into strict JSON.
Return only JSON with these fields:
{ExtractionResult.model_json_schema()}

Patient message:
{message}
"""
        llm_result = self.gemini_service.generate_structured(
            prompt=prompt,
            schema_model=ExtractionResult,
            fallback_payload=heuristic,
        )
        merged = dict(existing_facts)
        for key, value in llm_result.model_dump().items():
            if value is not None:
                merged[key] = value
        merged["primary_symptom"] = self._merge_primary_symptom(
            existing_primary=existing_facts.get("primary_symptom"),
            extracted_primary=merged.get("primary_symptom"),
        )
        return merged

    def _merge_primary_symptom(self, existing_primary: Any, extracted_primary: Any) -> str | None:
        existing = existing_primary if isinstance(existing_primary, str) and existing_primary in SYMPTOM_PRIORITIES else None
        extracted = extracted_primary if isinstance(extracted_primary, str) and extracted_primary in SYMPTOM_PRIORITIES else None
        if existing is None:
            return extracted
        if extracted is None:
            return existing
        if SYMPTOM_PRIORITIES[extracted] > SYMPTOM_PRIORITIES[existing]:
            return extracted
        return existing

    def _heuristic_extract(self, message: str) -> dict[str, Any]:
        lowered = message.lower()
        facts: dict[str, Any] = {}
        symptom_configs = {
            "chest pain": {
                "truthy": ["chest pain", "chest tightness", "chest pressure", "chest discomfort"],
                "falsy": [],
                "fact_key": "chest_pain",
            },
            "sore throat": {
                "truthy": ["sore throat", "throat pain"],
                "falsy": [],
                "fact_key": "sore_throat",
            },
            "fever": {
                "truthy": ["fever", "temperature"],
                "falsy": ["no fever", "without fever"],
                "fact_key": "fever",
            },
            "cough": {
                "truthy": ["cough", "coughing"],
                "falsy": [],
                "fact_key": "cough",
            },
            "abdominal pain": {
                "truthy": ["abdominal pain", "stomach pain", "stomach ache", "belly pain", "cramps"],
                "falsy": [],
                "fact_key": "abdominal_pain",
            },
            "headache": {
                "truthy": ["headache"],
                "falsy": [],
                "fact_key": "headache",
            },
        }
        matched_primary_symptoms: list[str] = []
        for symptom, config in symptom_configs.items():
            bool_value = parse_yes_no(lowered, config["truthy"], config["falsy"])
            if bool_value is True:
                matched_primary_symptoms.append(symptom)
                facts[config["fact_key"]] = True
            elif bool_value is False and config["fact_key"] != "fever":
                facts[config["fact_key"]] = False
        if matched_primary_symptoms:
            facts["primary_symptom"] = max(matched_primary_symptoms, key=lambda symptom: SYMPTOM_PRIORITIES[symptom])

        bool_map = {
            "shortness_of_breath": {
                "truthy": ["shortness of breath", "can't breathe", "hard to breathe", "barely breathe"],
                "falsy": [
                    "no shortness of breath",
                    "not short of breath",
                    "breathing is fine",
                    "breathing feels okay",
                    "breathing is normal",
                    "no breathing issues",
                    "no breathing trouble",
                    "can breathe",
                ],
            },
            "difficulty_breathing": {
                "truthy": ["difficulty breathing", "trouble breathing", "breathing difficulty"],
                "falsy": ["no difficulty breathing", "no trouble breathing"],
            },
            "difficulty_swallowing": {
                "truthy": ["difficulty swallowing", "hard to swallow", "trouble swallowing", "barely swallow", "cannot swallow"],
                "falsy": ["no difficulty swallowing", "no trouble swallowing", "swallowing is normal", "swallowing is okay"],
            },
            "sweating": {"truthy": ["sweating", "clammy", "sweaty"], "falsy": ["not sweating", "without sweating", "no sweating"]},
            "slurred_speech": {"truthy": ["slurred speech", "speech is slurred"], "falsy": []},
            "one_sided_weakness": {"truthy": ["one sided weakness", "one-sided weakness"], "falsy": []},
            "loss_of_consciousness": {"truthy": ["passed out", "loss of consciousness", "fainted", "collapsed"], "falsy": []},
            "vomiting": {"truthy": ["vomiting", "threw up"], "falsy": ["no vomiting", "not vomiting"]},
            "dehydration_signs": {
                "truthy": ["dehydrated", "dry mouth", "not peeing"],
                "falsy": ["no dehydration", "staying hydrated", "do not feel dehydrated", "not dehydrated", "without dehydration"],
            },
            "bloody_cough": {
                "truthy": ["bloody cough", "coughing blood", "cough up blood", "coughing up blood", "blood streaks"],
                "falsy": ["no blood in cough", "no bloody cough", "no blood"],
            },
            "blood_in_stool": {"truthy": ["blood in stool", "bloody stool", "blood in my stool"], "falsy": ["no blood in stool", "no blood"]},
            "urinary_symptoms": {"truthy": ["burning urination", "pain urinating"], "falsy": []},
            "stiff_neck": {"truthy": ["stiff neck", "neck feels stiff"], "falsy": ["no stiff neck"]},
            "light_sensitivity": {"truthy": ["light sensitivity", "photophobia"], "falsy": ["no light sensitivity"]},
            "worsening": {
                "truthy": ["worsening", "getting worse", "worse every day", "keeps getting worse"],
                "falsy": ["not getting worse", "stable", "no worsening", "without worsening", "not worsening"],
            },
        }
        for key, phrase_config in bool_map.items():
            bool_value = parse_yes_no(lowered, phrase_config["truthy"], phrase_config["falsy"])
            if bool_value is not None:
                facts[key] = bool_value

        fever_flag = parse_yes_no(lowered, ["fever", "temperature"], ["no fever", "without fever"])
        if fever_flag is not None:
            facts["fever"] = fever_flag

        severity = self._extract_severity(lowered)
        if severity:
            facts["severity"] = severity

        duration_days = self._extract_duration_days(lowered)
        if duration_days is not None:
            facts["duration_days"] = duration_days

        age_match = re.search(r"(\d+)\s*(year old|yo)", lowered)
        if age_match:
            facts["age_years"] = int(age_match.group(1))

        if "pregnan" in lowered:
            facts["pregnancy"] = True
        if any(
            contains_phrase(lowered, phrase)
            for phrase in ["drink fluids", "able to drink", "drink water", "drinking okay", "staying hydrated", "keeping fluids down", "can drink"]
        ):
            facts["able_to_drink_fluids"] = True
        if contains_phrase(lowered, "drinking fluids well"):
            facts["able_to_drink_fluids"] = True
        if contains_phrase(lowered, "drinking water"):
            facts["able_to_drink_fluids"] = True
        if any(
            contains_phrase(lowered, phrase)
            for phrase in ["cannot drink", "unable to drink", "can't keep fluids down", "cannot keep fluids down", "not able to drink"]
        ):
            facts["able_to_drink_fluids"] = False

        return facts

    def _extract_severity(self, lowered: str) -> str | None:
        if any(contains_phrase(lowered, phrase) for phrase in ["severe", "very hard", "very painful", "barely", "strong pain"]):
            return "severe"
        if any(contains_phrase(lowered, phrase) for phrase in ["moderate", "stable", "persistent"]):
            return "moderate"
        if any(contains_phrase(lowered, phrase) for phrase in ["mild", "minor", "light", "simple"]):
            return "mild"
        return None

    def _extract_duration_days(self, lowered: str) -> int | None:
        duration_match = re.search(r"(\d+)\s*(day|days)", lowered)
        if duration_match:
            return int(duration_match.group(1))
        week_match = re.search(r"(\d+)\s*(week|weeks)", lowered)
        if week_match:
            return int(week_match.group(1)) * 7
        if any(contains_phrase(lowered, phrase) for phrase in ["today", "yesterday", "this morning", "few hours", "started today"]):
            return 1
        if any(contains_phrase(lowered, phrase) for phrase in ["more than a week", "this week"]):
            return 7
        return None
