from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ObjectiveResult(BaseModel):
    objective: str
    direction: str
    confidence: float
    reason: str


class DecisionVariable(BaseModel):
    name: str
    lower_bound: float = 0.0
    upper_bound: float | None = None


class Constraint(BaseModel):
    name: str
    coefficients: list[float]
    bound: float
    relation: str = "<="


class OptimizationSolution(BaseModel):
    success: bool
    status: str
    objective_value: float | None = None
    decision_variables: dict[str, float] = Field(default_factory=dict)
    slack: list[float] = Field(default_factory=list)
    message: str = ""


class OptimizationRecommendation(BaseModel):
    title: str
    description: str
    priority: str


class OptimizationSummary(BaseModel):
    objective: str
    direction: str
    business_summary: str
    expected_impact: str
    confidence: float


class OptimizationResult(BaseModel):
    objective: ObjectiveResult
    variables: list[DecisionVariable]
    constraints: list[Constraint]
    solution: OptimizationSolution
    recommendations: list[OptimizationRecommendation]
    executive_summary: OptimizationSummary
    metadata: dict[str, Any] = Field(default_factory=dict)