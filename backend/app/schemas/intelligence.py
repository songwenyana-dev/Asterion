"""
Intelligence API Schemas

Public API contracts for the intelligence response envelope.
These are presentation-layer models, not domain models.
The domain models (ReasoningTrace, IntelligenceReport) remain
independent of the API contract.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Reasoning Stage (API enum)
# ---------------------------------------------------------------------------

class ReasoningStageSchema(str, Enum):
    """API-facing reasoning stages."""
    UNDERSTANDING = "understanding"
    ANALYSIS = "analysis"
    REASONING = "reasoning"
    DECISION = "decision"
    EXPLANATION = "explanation"


# ---------------------------------------------------------------------------
# Reasoning Step Type (API enum)
# ---------------------------------------------------------------------------

class ReasoningStepTypeSchema(str, Enum):
    """API-facing reasoning step types."""
    OBSERVATION = "observation"
    INFERENCE = "inference"
    HYPOTHESIS = "hypothesis"
    RECOMMENDATION = "recommendation"
    JUSTIFICATION = "justification"
    WARNING = "warning"


# ---------------------------------------------------------------------------
# Evidence
# ---------------------------------------------------------------------------

class EvidenceSchema(BaseModel):
    """A single piece of evidence supporting a reasoning step."""

    source: str = Field(..., description="Engine or component that produced this evidence")
    kind: str = Field(..., description="Type of evidence (measurement, concept_match, relationship, model_output, constraint, assumption, rule)")
    summary: str = Field(..., description="Human-readable description")
    reference: str | None = Field(default=None, description="Pointer to supporting artifact")
    confidence: float | None = Field(default=None, ge=0.0, le=1.0, description="Confidence in this evidence")

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Reasoning Step
# ---------------------------------------------------------------------------

class ReasoningStepSchema(BaseModel):
    """A single reasoning step in the API response."""

    id: str = Field(..., description="Unique step identifier")
    stage: ReasoningStageSchema = Field(..., description="Reasoning stage")
    type: ReasoningStepTypeSchema = Field(..., description="Step type")
    producer: str = Field(..., description="Engine that produced this step")
    title: str = Field(..., description="Short human-readable summary")
    message: str = Field(..., description="Full explanation")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0.0 to 1.0)")
    evidence: list[EvidenceSchema] = Field(default_factory=list, description="Supporting evidence items")
    depends_on: list[str] = Field(default_factory=list, description="IDs of steps this one builds upon")
    created_at: datetime | None = Field(default=None, description="When this step was produced")

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Reasoning Trace
# ---------------------------------------------------------------------------

class ReasoningTraceSchema(BaseModel):
    """The complete reasoning chain in the API response."""

    id: str = Field(..., description="Trace identifier")
    steps: list[ReasoningStepSchema] = Field(default_factory=list, description="Ordered reasoning steps")

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Intelligence Report
# ---------------------------------------------------------------------------

class IntelligenceReportSchema(BaseModel):
    """Executive intelligence report in the API response."""

    id: str = Field(..., description="Report identifier")
    summary: str = Field(..., description="Executive summary")
    step_count: int = Field(..., description="Number of reasoning steps")

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Intelligence Envelope
# ---------------------------------------------------------------------------

class IntelligenceSchema(BaseModel):
    """Top-level intelligence response envelope.

    The report field is null until the IntelligenceReportBuilder
    is fully wired. The trace is always present.
    """

    report: IntelligenceReportSchema | None = Field(default=None, description="Executive report (null until wired)")
    trace: ReasoningTraceSchema = Field(..., description="Complete reasoning trace")


# ---------------------------------------------------------------------------
# Upload Response
# ---------------------------------------------------------------------------

class UploadResponse(BaseModel):
    """Complete upload response combining dashboard and intelligence."""

    dashboard: dict = Field(..., description="Dashboard presentation data")
    intelligence: IntelligenceSchema = Field(..., description="Intelligence envelope with trace and report")