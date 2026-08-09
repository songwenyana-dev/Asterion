"""
Deterministic Intelligence Report Builder — Coordinates report construction.

Validates the reasoning trace, generates an executive summary,
and assembles the final IntelligenceReport.
"""

from app.core.validation.validation_result import ValidationResult
from app.reasoning.model.reasoning_trace import ReasoningTrace
from app.intelligence.exceptions.intelligence_validation_error import IntelligenceValidationError
from app.intelligence.generation.executive_summary_generator import ExecutiveSummaryGenerator
from app.intelligence.identity.report_id_generator import ReportIdGenerator
from app.intelligence.intelligence_report import IntelligenceReport
from app.intelligence.validation.traceability_validator import TraceabilityValidator
from app.intelligence.builder.intelligence_report_builder import IntelligenceReportBuilder


class DeterministicIntelligenceReportBuilder(IntelligenceReportBuilder):
    """Builds an IntelligenceReport using deterministic aggregation.

    Flow:
        1. Validate the reasoning trace
        2. Generate the executive summary
        3. Assemble and return the IntelligenceReport
    """

    def __init__(
        self,
        summary_generator: ExecutiveSummaryGenerator,
        traceability_validator: TraceabilityValidator,
        id_generator: ReportIdGenerator,
    ) -> None:
        self._summary_generator = summary_generator
        self._traceability_validator = traceability_validator
        self._id_generator = id_generator

    def build(
        self,
        reasoning_trace: ReasoningTrace,
    ) -> IntelligenceReport:
        # Generate summary
        summary = self._summary_generator.generate(reasoning_trace)

        # Validate
        result: ValidationResult = self._traceability_validator.validate(
            summary=summary,
            reasoning_trace=reasoning_trace,
        )

        if not result.is_valid:
            raise IntelligenceValidationError(
                f"Summary failed validation: {'; '.join(result.violations)}"
            )

        # Assemble
        return IntelligenceReport(
            id=self._id_generator.generate(),
            summary=summary,
            reasoning_trace=reasoning_trace,
        )