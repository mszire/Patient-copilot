from __future__ import annotations

import logging

from langgraph.graph import END, START, StateGraph

from app.graph.state import GraphState
from app.logging import log_timing
from app.models.schemas import ConversationState
from app.nodes.disposition import DispositionNode
from app.nodes.emergency_check import EmergencyCheckNode
from app.nodes.explanation import ExplanationNode
from app.nodes.fact_extraction import FactExtractionNode
from app.nodes.intake import IntakeNode
from app.nodes.missing_information import MissingInformationNode
from app.nodes.protocol_selection import ProtocolSelectionNode
from app.nodes.question_generation import QuestionGenerationNode
from app.nodes.safety_validator import SafetyValidatorNode


WAIT_FOR_USER = "WAIT_FOR_USER"


class TriageWorkflow:
    def __init__(
        self,
        intake_node: IntakeNode,
        fact_extraction_node: FactExtractionNode,
        emergency_check_node: EmergencyCheckNode,
        protocol_selection_node: ProtocolSelectionNode,
        missing_information_node: MissingInformationNode,
        question_generation_node: QuestionGenerationNode,
        disposition_node: DispositionNode,
        safety_validator_node: SafetyValidatorNode,
        explanation_node: ExplanationNode,
        logger: logging.Logger | None = None,
    ):
        self.logger = logger or logging.getLogger(__name__)
        self.graph = self._build_graph(
            intake_node=intake_node,
            fact_extraction_node=fact_extraction_node,
            emergency_check_node=emergency_check_node,
            protocol_selection_node=protocol_selection_node,
            missing_information_node=missing_information_node,
            question_generation_node=question_generation_node,
            disposition_node=disposition_node,
            safety_validator_node=safety_validator_node,
            explanation_node=explanation_node,
        )

    def _build_graph(self, **nodes: object):
        graph = StateGraph(GraphState)

        graph.add_node("IntakeNode", self._wrap("IntakeNode", nodes["intake_node"].run))
        graph.add_node("FactExtractionNode", self._wrap("FactExtractionNode", nodes["fact_extraction_node"].run))
        graph.add_node("EmergencyCheckNode", self._wrap("EmergencyCheckNode", nodes["emergency_check_node"].run))
        graph.add_node("ProtocolSelectionNode", self._wrap("ProtocolSelectionNode", nodes["protocol_selection_node"].run))
        graph.add_node("MissingInformationNode", self._wrap("MissingInformationNode", nodes["missing_information_node"].run))
        graph.add_node("QuestionGenerationNode", self._wrap("QuestionGenerationNode", nodes["question_generation_node"].run))
        graph.add_node("DispositionNode", self._wrap("DispositionNode", nodes["disposition_node"].run))
        graph.add_node("SafetyValidatorNode", self._wrap("SafetyValidatorNode", nodes["safety_validator_node"].run))
        graph.add_node("ExplanationNode", self._wrap("ExplanationNode", nodes["explanation_node"].run))

        graph.add_edge(START, "IntakeNode")
        graph.add_edge("IntakeNode", "FactExtractionNode")
        graph.add_edge("FactExtractionNode", "EmergencyCheckNode")
        graph.add_conditional_edges(
            "EmergencyCheckNode",
            self._route_after_emergency,
            {"ExplanationNode": "ExplanationNode", "ProtocolSelectionNode": "ProtocolSelectionNode"},
        )
        graph.add_edge("ProtocolSelectionNode", "MissingInformationNode")
        graph.add_conditional_edges(
            "MissingInformationNode",
            self._route_after_missing_information,
            {"QuestionGenerationNode": "QuestionGenerationNode", "DispositionNode": "DispositionNode"},
        )
        graph.add_edge("QuestionGenerationNode", END)
        graph.add_edge("DispositionNode", "SafetyValidatorNode")
        graph.add_edge("SafetyValidatorNode", "ExplanationNode")
        graph.add_edge("ExplanationNode", END)
        return graph.compile()

    def _wrap(self, node_name: str, fn):
        def wrapped(raw_state) -> dict:
            state = ConversationState.model_validate(raw_state)
            with log_timing(
                self.logger,
                node_name,
                enrich=lambda: {
                    "conversation_id": state.conversation_id,
                    "matched_protocol": state.selected_protocol,
                    "disposition": state.disposition,
                    "emergency_rule": state.emergency_rule,
                },
            ):
                updated = fn(state)
                return updated.model_dump(mode="python")

        return wrapped

    @staticmethod
    def _route_after_emergency(raw_state) -> str:
        state = ConversationState.model_validate(raw_state)
        return "ExplanationNode" if state.emergency_detected else "ProtocolSelectionNode"

    @staticmethod
    def _route_after_missing_information(raw_state) -> str:
        state = ConversationState.model_validate(raw_state)
        return "QuestionGenerationNode" if state.missing_facts else "DispositionNode"

    def invoke(self, state: ConversationState) -> ConversationState:
        result = self.graph.invoke(state.model_dump(mode="python"))
        return ConversationState.model_validate(result)
