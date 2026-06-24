from app.models.common import ConversationStatus, Disposition

from app.agents.triage_agent import TriageAgent
from app.config import get_settings
from app.models.schemas import ConversationState


def test_graph_routes_emergency_without_follow_up_questions():
    agent = TriageAgent(get_settings())
    result = agent.run_turn(ConversationState(current_patient_message="I have chest pain and shortness of breath."))
    assert result.emergency_detected is True
    assert result.disposition == Disposition.EMERGENCY
    assert result.next_question is None


def test_graph_requests_missing_information_when_needed():
    agent = TriageAgent(get_settings())
    result = agent.run_turn(ConversationState(current_patient_message="I have a cough."))
    assert isinstance(result, ConversationState)
    assert result.next_question is not None
    assert result.status == ConversationStatus.IN_PROGRESS


def test_graph_escalates_after_unmapped_follow_up_instead_of_looping_forever():
    agent = TriageAgent(get_settings())
    first = agent.run_turn(ConversationState(current_patient_message="I feel off and unwell."))
    assert first.next_question is not None

    first.current_patient_message = "Still just feeling off and tired."
    second = agent.run_turn(first)
    assert second.status == ConversationStatus.COMPLETED
    assert second.disposition == Disposition.URGENT_CARE
