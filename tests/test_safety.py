from app.models.common import Disposition
from app.services.safety import SafetyValidator


def test_safety_validator_prevents_self_care_for_chest_pain():
    validator = SafetyValidator()
    disposition, reasons = validator.validate(
        disposition=Disposition.SELF_CARE,
        facts={"chest_pain": True},
        emergency_detected=False,
    )
    assert disposition == Disposition.URGENT_CARE
    assert reasons


def test_safety_validator_promotes_emergency():
    validator = SafetyValidator()
    disposition, reasons = validator.validate(
        disposition=Disposition.PRIMARY_CARE,
        facts={"shortness_of_breath": True},
        emergency_detected=True,
    )
    assert disposition == Disposition.EMERGENCY
    assert reasons


def test_safety_validator_defaults_unsupported_symptoms_to_urgent_care():
    validator = SafetyValidator()
    disposition, reasons = validator.validate(
        disposition=Disposition.PRIMARY_CARE,
        facts={"dizziness": True},
        emergency_detected=False,
        selected_protocol=None,
        uncertainty_flags=["unsupported_or_unclear_symptom"],
    )
    assert disposition == Disposition.URGENT_CARE
    assert reasons
