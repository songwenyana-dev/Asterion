"""
Intelligence Mapper — Converts domain models to API schemas.

This module owns the mapping between the intelligence domain
(ReasoningTrace, IntelligenceReport, Evidence) and the API
presentation layer (ReasoningTraceSchema, IntelligenceReportSchema).

The API layer never touches domain objects directly.
The domain layer never knows about Pydantic schemas.
"""

from __future__ import annotations

from app.reasoning.model.evidence import Evidence
from app.reasoning.model.reasoning_step import ReasoningStep
from app.reasoning.model.reasoning_trace import ReasoningTrace
from app.intelligence.intelligence_report import IntelligenceReport
from app.schemas.intelligence import (
    EvidenceSchema,
    IntelligenceReportSchema,
    IntelligenceSchema,
    ReasoningStageSchema,
    ReasoningStepSchema,
    ReasoningStepTypeSchema,
    ReasoningTraceSchema,
)


# ---------------------------------------------------------------------------
# Evidence
# ---------------------------------------------------------------------------

def to_evidence_schema(evidence: Evidence) -> EvidenceSchema:
    """Map a domain Evidence to its API schema."""
    return EvidenceSchema(
        source=evidence.source,
        kind=evidence.kind.value,
        summary=evidence.summary,
        reference=evidence.reference,
        confidence=evidence.confidence,
    )


def to_evidence_schemas(
    evidence_items: tuple[Evidence, ...],
) -> list[EvidenceSchema]:
    """Map multiple Evidence objects to API schemas."""
    return [to_evidence_schema(e) for e in evidence_items]


# ---------------------------------------------------------------------------
# Reasoning Step
# ---------------------------------------------------------------------------

def to_reasoning_step_schema(step: ReasoningStep) -> ReasoningStepSchema:
    """Map a domain ReasoningStep to its API schema."""
    return ReasoningStepSchema(
        id=step.id,
        stage=ReasoningStageSchema(step.stage.value),
        type=ReasoningStepTypeSchema(step.type.value),
        producer=step.producer,
        title=step.title,
        message=step.message,
        confidence=step.confidence,
        evidence=to_evidence_schemas(step.evidence),
        depends_on=list(step.depends_on),
        created_at=step.created_at,
    )


def to_reasoning_step_schemas(
    steps: tuple[ReasoningStep, ...],
) -> list[ReasoningStepSchema]:
    """Map multiple ReasoningSteps to API schemas."""
    return [to_reasoning_step_schema(step) for step in steps]


# ---------------------------------------------------------------------------
# Reasoning Trace
# ---------------------------------------------------------------------------

def to_reasoning_trace_schema(trace: ReasoningTrace) -> ReasoningTraceSchema:
    """Map a domain ReasoningTrace to its API schema."""
    return ReasoningTraceSchema(
        id=trace.id,
        steps=to_reasoning_step_schemas(trace.steps),
    )


# ---------------------------------------------------------------------------
# Intelligence Report
# ---------------------------------------------------------------------------

def to_intelligence_report_schema(report: IntelligenceReport) -> IntelligenceReportSchema:
    """Map a domain IntelligenceReport to its API schema."""
    return IntelligenceReportSchema(
        id=report.id,
        summary=report.summary,
        step_count=len(report.reasoning_trace.steps),
    )


# ---------------------------------------------------------------------------
# Intelligence Envelope
# ---------------------------------------------------------------------------

def to_intelligence_schema(
    trace: ReasoningTrace,
    report: IntelligenceReport | None = None,
) -> IntelligenceSchema:
    """Build the full intelligence response envelope."""
    return IntelligenceSchema(
        report=to_intelligence_report_schema(report) if report else None,
        trace=to_reasoning_trace_schema(trace),
    )