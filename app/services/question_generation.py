from __future__ import annotations

from app.models.schemas import QuestionGenerationResult
from app.services.gemini import GeminiService


FIELD_QUESTION_MAP = {
    "duration_days": "How many days have you had this symptom?",
    "fever": "Do you have a fever?",
    "difficulty_swallowing": "Are you having trouble swallowing?",
    "severity": "Would you describe it as mild, moderate, or severe?",
    "shortness_of_breath": "Are you feeling short of breath?",
    "difficulty_breathing": "Are you having trouble breathing?",
    "sweating": "Are you also sweating or feeling clammy?",
    "vomiting": "Have you been vomiting?",
    "able_to_drink_fluids": "Are you able to keep fluids down?",
    "dehydration_signs": "Do you feel dehydrated, like a very dry mouth or very little urination?",
    "bloody_cough": "Have you coughed up any blood?",
    "blood_in_stool": "Have you noticed blood in your stool?",
    "stiff_neck": "Do you have a stiff neck?",
    "light_sensitivity": "Are bright lights bothering you more than usual?",
    "worsening": "Are your symptoms getting worse?",
}


class QuestionGenerator:
    def __init__(self, gemini_service: GeminiService):
        self.gemini_service = gemini_service

    def generate(self, missing_fields: list[str]) -> str:
        fallback = {"question": " ".join(FIELD_QUESTION_MAP.get(field, f"Can you tell me about {field.replace('_', ' ')}?") for field in missing_fields[:3])}
        prompt = f"""
You are generating a concise patient follow-up question.
Ask only for these missing fields: {missing_fields}
Avoid jargon. Return strict JSON with field: question.
"""
        result = self.gemini_service.generate_structured(
            prompt=prompt,
            schema_model=QuestionGenerationResult,
            fallback_payload=fallback,
        )
        return result.question
