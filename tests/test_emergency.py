from app.services.emergency import EmergencyDetector


def test_emergency_detector_matches_chest_pain_and_shortness_of_breath():
    detector = EmergencyDetector()
    result = detector.detect({"chest_pain": True, "shortness_of_breath": True})
    assert result is not None
    assert result.rule_id == "ER-001"


def test_emergency_detector_returns_none_for_non_emergency():
    detector = EmergencyDetector()
    result = detector.detect({"cough": True, "fever": False})
    assert result is None
