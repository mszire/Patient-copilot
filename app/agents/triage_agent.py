from __future__ import annotations

import logging

from app.config import Settings
from app.graph.workflow import TriageWorkflow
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
from app.services.disposition import DispositionEngine, MissingInformationAnalyzer, ProtocolSelector
from app.services.emergency import EmergencyDetector
from app.services.explanation import ExplanationGenerator
from app.services.fact_extraction import FactExtractor
from app.services.gemini import GeminiService
from app.services.protocol_loader import ProtocolLoader
from app.services.question_generation import QuestionGenerator
from app.services.safety import SafetyValidator


class TriageAgent:
    def __init__(self, settings: Settings):
        logger = logging.getLogger(__name__)
        gemini = GeminiService(settings=settings, logger=logger)
        protocol_loader = ProtocolLoader(settings=settings)
        self.workflow = TriageWorkflow(
            intake_node=IntakeNode(),
            fact_extraction_node=FactExtractionNode(FactExtractor(gemini)),
            emergency_check_node=EmergencyCheckNode(EmergencyDetector()),
            protocol_selection_node=ProtocolSelectionNode(ProtocolSelector()),
            missing_information_node=MissingInformationNode(MissingInformationAnalyzer(), protocol_loader),
            question_generation_node=QuestionGenerationNode(QuestionGenerator(gemini)),
            disposition_node=DispositionNode(DispositionEngine(protocol_loader)),
            safety_validator_node=SafetyValidatorNode(SafetyValidator(logger)),
            explanation_node=ExplanationNode(ExplanationGenerator(gemini)),
            logger=logger,
        )

    def run_turn(self, state: ConversationState) -> ConversationState:
        return self.workflow.invoke(state)
