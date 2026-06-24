from app.config import get_settings
from app.models.common import Disposition
from app.services.disposition import DispositionEngine
from app.services.fact_extraction import FactExtractor
from app.services.gemini import GeminiService
from app.services.protocol_loader import ProtocolLoader


def test_protocol_engine_matches_self_care_sore_throat():
    engine = DispositionEngine(ProtocolLoader(get_settings()))
    result = engine.evaluate(
        "sore_throat",
        {"fever": False, "difficulty_swallowing": False, "severity": "mild", "duration_days": 2},
    )
    assert result.disposition == Disposition.SELF_CARE
    assert result.rule_id == "ST-001"


def test_protocol_engine_partial_match_escalates():
    engine = DispositionEngine(ProtocolLoader(get_settings()))
    result = engine.evaluate("fever", {"duration_days": 3, "able_to_drink_fluids": True})
    assert result.disposition == Disposition.PRIMARY_CARE
    assert result.rule_id == "FV-002"


def test_protocol_engine_returns_unknown_when_no_rule_matches():
    engine = DispositionEngine(ProtocolLoader(get_settings()))
    result = engine.evaluate(
        "chest_pain",
        {"duration_days": 3, "severity": "mild", "shortness_of_breath": False, "sweating": False},
    )
    assert result.disposition is None
    assert "no_rule_matched" in result.uncertainty_flags


def test_extractor_respects_negation_for_fever():
    extractor = FactExtractor(GeminiService(get_settings()))
    facts = extractor.extract("I have a sore throat and no fever.", {})
    assert facts["fever"] is False
