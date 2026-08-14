"""
Question Answering — Natural-language question answering over analytical results.

This module provides the architecture for answering business questions
about an uploaded dataset. It does NOT send raw data to an LLM.

The architecture:

1. Parse the question to identify the analytical capability required.
2. Identify relevant columns/business concepts.
3. Execute or retrieve the relevant analysis.
4. Gather evidence.
5. Reason over the evidence.
6. Produce an answer with uncertainty and supporting evidence.

If an LLM integration is not configured, deterministic/statistical
question answering still works.
"""

from __future__ import annotations

import re
from typing import Any

import pandas as pd

from app.engines.analytics_engine import AnalyticsEngine
from app.engines.discovery_engine import DiscoveryEngine
from app.engines.forecasting_engine import ForecastingEngine
from app.engines.optimization import OptimizationEngine
from app.engines.predictive_engine import PredictiveEngine
from app.engines.statistical_engine import StatisticalEngine
from app.services.dataset_profiler import DatasetProfiler

from ..intelligence.evidence import Evidence, EvidenceType


class QuestionAnswerer:
    """
    Answers natural-language questions about a dataset.

    This is a deterministic question-answering system. It does not
    call external LLMs. All answers are derived from actual data and
    analytical results.
    """

    def __init__(self) -> None:
        self.profiler = DatasetProfiler()
        self.statistical_engine = StatisticalEngine()
        self.analytics_engine = AnalyticsEngine()
        self.predictive_engine = PredictiveEngine()
        self.forecasting_engine = ForecastingEngine()
        self.optimization_engine = OptimizationEngine()
        self.discovery_engine = DiscoveryEngine()

    def answer(
        self,
        question: str,
        dataframe: pd.DataFrame,
    ) -> dict[str, Any]:
        """
        Answer a natural-language question about the dataset.

        Args:
            question: The user's question.
            dataframe: The source dataset.

        Returns:
            A dict containing:
                - question: the original question
                - answer: the synthesized answer
                - evidence: supporting evidence
                - confidence: confidence in the answer
                - limitations: known limitations
                - capability_used: which analytical capability was used
        """
        question_lower = question.lower().strip()

        if not question_lower:
            return {
                "question": question,
                "answer": "Please provide a question.",
                "evidence": [],
                "confidence": 0.0,
                "limitations": ["No question provided."],
                "capability_used": "none",
            }

        if any(
            phrase in question_lower
            for phrase in ["why did", "what caused", "what is driving"]
        ):
            return self._answer_why_question(
                question, dataframe, question_lower
            )

        if any(
            phrase in question_lower
            for phrase in ["which factor", "what is most associated", "what correlates"]
        ):
            return self._answer_correlation_question(
                question, dataframe, question_lower
            )

        if any(
            phrase in question_lower
            for phrase in ["what should", "what to focus", "recommend"]
        ):
            return self._answer_recommendation_question(
                question, dataframe, question_lower
            )

        if any(
            phrase in question_lower
            for phrase in [
                "what will happen",
                "what is likely to happen",
                "forecast",
                "predict next",
                "future",
                "next period",
                "next month",
                "next quarter",
                "projection",
            ]
        ):
            return self._answer_forecast_question(
                question, dataframe, question_lower
            )

        if any(
            phrase in question_lower
            for phrase in ["can we improve", "optimize", "what if"]
        ):
            return self._answer_optimization_question(
                question, dataframe, question_lower
            )

        if any(
            phrase in question_lower
            for phrase in ["how confident", "certain", "evidence"]
        ):
            return self._answer_confidence_question(
                question, dataframe, question_lower
            )

        return self._answer_general_question(question, dataframe, question_lower)

    def _answer_why_question(
        self,
        question: str,
        dataframe: pd.DataFrame,
        question_lower: str,
    ) -> dict[str, Any]:
        analytics = self.analytics_engine.analyze(dataframe)
        correlations = analytics.get("strongest_correlations", [])
        predictive = self.predictive_engine.predict(dataframe)

        evidence = []
        answer_parts = []

        if correlations:
            top = correlations[0]
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.CORRELATION,
                    description=(
                        f"Strongest correlation: {top['column_1']} vs "
                        f"{top['column_2']} (r={top['correlation']:.3f})."
                    ),
                    source="analytics.strongest_correlations",
                    value=top,
                    confidence=0.8,
                )
            )
            answer_parts.append(
                f"The strongest observed relationship is between "
                f"{top['column_1']} and {top['column_2']} "
                f"(correlation: {top['correlation']:.3f})."
            )

        if predictive.get("available"):
            top_features = predictive.get("top_features", [])[:3]
            if top_features:
                feature_names = [f["feature"] for f in top_features]
                evidence.append(
                    Evidence(
                        evidence_type=EvidenceType.FEATURE_IMPORTANCE,
                        description=(
                            f"Most important predictive features: "
                            f"{', '.join(feature_names)}"
                        ),
                        source="predictive.top_features",
                        value=top_features,
                        confidence=predictive.get("target_confidence", 0.0)
                        / 100.0,
                    )
                )
                answer_parts.append(
                    f"The model identifies {feature_names[0]} as the "
                    f"most important predictor."
                )

        if not answer_parts:
            return {
                "question": question,
                "answer": (
                    "Insufficient evidence to determine causation from "
                    "this dataset alone. Correlation analysis and "
                    "predictive modeling did not identify strong drivers. "
                    "Domain knowledge or additional data may be required."
                ),
                "evidence": self._serialize_evidence(evidence),
                "confidence": 0.3,
                "limitations": [
                    "Correlation does not imply causation.",
                    "No causal inference model was applied.",
                    "More data or domain knowledge may be needed.",
                ],
                "capability_used": "correlation_analysis + predictive_modeling",
            }

        answer = (
            "Based on observed associations (not proven causation): "
            + " ".join(answer_parts)
            + " This is an association, not a proven causal relationship."
        )

        return {
            "question": question,
            "answer": answer,
            "evidence": self._serialize_evidence(evidence),
            "confidence": 0.6,
            "limitations": [
                "Association does not imply causation.",
                "Confounding variables may explain the relationship.",
                "Domain knowledge is required to establish causality.",
            ],
            "capability_used": "correlation_analysis + predictive_modeling",
        }

    def _answer_correlation_question(
        self,
        question: str,
        dataframe: pd.DataFrame,
        question_lower: str,
    ) -> dict[str, Any]:
        analytics = self.analytics_engine.analyze(dataframe)
        correlations = analytics.get("strongest_correlations", [])

        evidence = []
        for item in correlations[:5]:
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.CORRELATION,
                    description=(
                        f"Correlation between {item['column_1']} and "
                        f"{item['column_2']} is {item['correlation']:.3f}."
                    ),
                    source="analytics.strongest_correlations",
                    value=item,
                    confidence=1.0,
                )
            )

        if not correlations:
            return {
                "question": question,
                "answer": (
                    "No strong correlations were found in this dataset. "
                    "This may indicate weak linear relationships or that "
                    "relationships are nonlinear."
                ),
                "evidence": [],
                "confidence": 0.5,
                "limitations": [
                    "Only linear correlations were measured.",
                    "Nonlinear relationships were not detected.",
                ],
                "capability_used": "correlation_analysis",
            }

        top = correlations[0]
        answer = (
            f"The strongest relationship is between {top['column_1']} "
            f"and {top['column_2']} (r={top['correlation']:.3f}). "
            f"This {'positive' if top['correlation'] > 0 else 'negative'} "
            f"relationship means that as one variable changes, the other "
            f"tends to change in the same {'positive' if top['correlation'] > 0 else 'opposite'} direction. "
            f"Correlation does not imply causation."
        )

        return {
            "question": question,
            "answer": answer,
            "evidence": self._serialize_evidence(evidence),
            "confidence": 0.8,
            "limitations": [
                "Correlation does not imply causation.",
                "Only linear relationships were measured.",
            ],
            "capability_used": "correlation_analysis",
        }

    def _answer_recommendation_question(
        self,
        question: str,
        dataframe: pd.DataFrame,
        question_lower: str,
    ) -> dict[str, Any]:
        profile = self.profiler.profile(dataframe)
        discoveries = self.discovery_engine.discover(dataframe)
        analytics = self.analytics_engine.analyze(dataframe)
        predictive = self.predictive_engine.predict(dataframe)

        evidence = []
        recommendations = []

        if predictive.get("available"):
            top_features = predictive.get("top_features", [])[:3]
            metrics = predictive.get("metrics", {})
            r2 = metrics.get("r2_score")
            
            if top_features and r2 is not None and r2 >= 0.3:
                for f in top_features:
                    evidence.append(
                        Evidence(
                            evidence_type=EvidenceType.FEATURE_IMPORTANCE,
                            description=(
                                f"Feature {f['feature']} importance: "
                                f"{f['importance']:.4f}"
                            ),
                            source="predictive.top_features",
                            value=f,
                            confidence=predictive.get(
                                "target_confidence", 0.0
                            )
                            / 100.0,
                        )
                    )
                recommendations.append(
                    f"Focus on {top_features[0]['feature']} — it has the "
                    f"highest predictive importance ({top_features[0]['importance']:.4f})."
                )
            elif r2 is not None and r2 < 0.0:
                recommendations.append(
                    "The predictive model has negative R² and is not suitable "
                    "for guiding decisions. Re-evaluate the target or features."
                )
            elif r2 is not None and r2 < 0.3:
                recommendations.append(
                    "The model has weak predictive power (R² < 0.3). "
                    "Collect more data or improve features before acting on predictions."
                )

        correlations = analytics.get("strongest_correlations", [])
        if correlations:
            top = correlations[0]
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.CORRELATION,
                    description=(
                        f"Strongest correlation: {top['column_1']} vs "
                        f"{top['column_2']} (r={top['correlation']:.3f})."
                    ),
                    source="analytics.strongest_correlations",
                    value=top,
                    confidence=1.0,
                )
            )
            recommendations.append(
                f"The relationship between {top['column_1']} and "
                f"{top['column_2']} is notable (r={top['correlation']:.3f}) "
                f"and may warrant strategic attention."
            )

        if not recommendations:
            recommendations.append(
                "Insufficient evidence for specific recommendations. "
                "Collect more data or define clearer business objectives."
            )

        answer = (
            "Based on the available analysis: "
            + " ".join(recommendations)
        )

        return {
            "question": question,
            "answer": answer,
            "evidence": self._serialize_evidence(evidence),
            "confidence": 0.6,
            "limitations": [
                "Recommendations are based on statistical patterns, not causal proof.",
                "Business context may change the optimal action.",
            ],
            "capability_used": "predictive_modeling + correlation_analysis",
        }

    def _answer_forecast_question(
        self,
        question: str,
        dataframe: pd.DataFrame,
        question_lower: str,
    ) -> dict[str, Any]:
        forecast = self.forecasting_engine.forecast(dataframe)

        if not forecast.get("available"):
            return {
                "question": question,
                "answer": (
                    f"Cannot produce a forecast: {forecast.get('reason', 'Unknown reason')}. "
                    "Forecasting requires a datetime column and sufficient historical observations."
                ),
                "evidence": [],
                "confidence": 0.0,
                "limitations": [
                    "No valid time dimension detected.",
                    "Forecasting requires at least 8 observations.",
                ],
                "capability_used": "forecasting",
            }

        forecast_items = forecast.get("forecast", [])[:3]
        evidence = [
            Evidence(
                evidence_type=EvidenceType.FORECAST_VALUE,
                description=(
                    f"Forecast for {forecast.get('target')} using "
                    f"{forecast.get('method')}."
                ),
                source="forecasting.method",
                value=forecast.get("method"),
                confidence=0.7,
                is_heuristic=True,
            )
        ]
        for item in forecast_items:
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.FORECAST_VALUE,
                    description=(
                        f"Period {item['period']}: predicted "
                        f"{item['prediction']:.2f} "
                        f"(bounds: {item['lower_bound']:.2f} - "
                        f"{item['upper_bound']:.2f})."
                    ),
                    source=f"forecasting.forecast.{item['period']}",
                    value=item,
                    confidence=0.7,
                    is_heuristic=True,
                )
            )

        answer_parts = [
            f"Forecast for {forecast.get('target')} ({forecast.get('method')}):"
        ]
        for item in forecast_items:
            answer_parts.append(
                f"  {item['period']}: {item['prediction']:.2f} "
                f"(95% CI: {item['lower_bound']:.2f} - {item['upper_bound']:.2f})"
            )

        return {
            "question": question,
            "answer": "\n".join(answer_parts),
            "evidence": self._serialize_evidence(evidence),
            "confidence": 0.7,
            "limitations": [
                "Forecast assumes historical patterns continue.",
                "Prediction intervals are approximate (RMSE-based).",
                "No external factors or interventions are modeled.",
            ],
            "capability_used": "forecasting",
        }

    def _answer_optimization_question(
        self,
        question: str,
        dataframe: pd.DataFrame,
        question_lower: str,
    ) -> dict[str, Any]:
        optimization = self.optimization_engine.optimize(dataframe)
        solution = optimization.get("solution", {})
        readiness = optimization.get("readiness", {})

        if not solution.get("success"):
            return {
                "question": question,
                "answer": (
                    f"Cannot optimize: {solution.get('message', 'Unknown reason')}. "
                    f"Readiness: {readiness.get('summary', 'Not assessed')}."
                ),
                "evidence": [],
                "confidence": 0.0,
                "limitations": readiness.get("reasons", []),
                "capability_used": "optimization",
            }

        decision_vars = solution.get("decision_variables", {})
        objective = optimization.get("objective", {})

        evidence = [
            Evidence(
                evidence_type=EvidenceType.OPTIMIZATION_OBJECTIVE,
                description=(
                    f"Objective: {objective.get('direction')} "
                    f"{objective.get('objective')}"
                ),
                source="optimization.objective",
                value=objective,
                confidence=readiness.get("score", 0.0),
            )
        ]
        for var, value in decision_vars.items():
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.OPTIMIZATION_VARIABLE,
                    description=f"Optimal {var}: {value:.4f}",
                    source=f"optimization.solution.decision_variables.{var}",
                    value=value,
                    confidence=readiness.get("score", 0.0),
                )
            )

        answer_parts = [
            f"Optimal strategy ({objective.get('direction')} "
            f"{objective.get('objective')}):"
        ]
        for var, value in decision_vars.items():
            answer_parts.append(f"  {var} = {value:.4f}")

        return {
            "question": question,
            "answer": "\n".join(answer_parts),
            "evidence": self._serialize_evidence(evidence),
            "confidence": readiness.get("score", 0.0),
            "limitations": [
                "Optimization is based on heuristic objective detection.",
                "Constraints were modeled heuristically.",
                "Results require business validation.",
            ],
            "capability_used": "optimization",
        }

    def _answer_confidence_question(
        self,
        question: str,
        dataframe: pd.DataFrame,
        question_lower: str,
    ) -> dict[str, Any]:
        profile = self.profiler.profile(dataframe)
        analytics = self.analytics_engine.analyze(dataframe)
        predictive = self.predictive_engine.predict(dataframe)

        evidence = []
        factors = []

        row_count = profile.get("rows", 0)
        if row_count >= 100:
            factors.append("Large sample size increases reliability.")
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.SOURCE_OBSERVATION,
                    description=f"Sample size: {row_count} rows.",
                    source="dataset_profile.rows",
                    value=row_count,
                    confidence=0.9,
                )
            )
        elif row_count >= 20:
            factors.append("Moderate sample size.")
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.SOURCE_OBSERVATION,
                    description=f"Sample size: {row_count} rows.",
                    source="dataset_profile.rows",
                    value=row_count,
                    confidence=0.7,
                )
            )
        else:
            factors.append("Small sample size reduces reliability.")
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.SOURCE_OBSERVATION,
                    description=f"Sample size: {row_count} rows (small).",
                    source="dataset_profile.rows",
                    value=row_count,
                    confidence=0.4,
                )
            )

        missing = profile.get("missing_values", 0)
        if missing == 0:
            factors.append("No missing values.")
        else:
            factors.append(f"{missing} missing values may reduce confidence.")

        if predictive.get("available"):
            metrics = predictive.get("metrics", {})
            if "r2_score" in metrics and metrics["r2_score"] is not None:
                factors.append(
                    f"Model R² = {metrics['r2_score']:.3f}."
                )
            elif "accuracy" in metrics:
                factors.append(
                    f"Model accuracy = {metrics['accuracy']:.3f}."
                )

        answer = (
            "Confidence assessment: " + " ".join(factors)
            if factors
            else "Insufficient information to assess confidence."
        )

        return {
            "question": question,
            "answer": answer,
            "evidence": self._serialize_evidence(evidence),
            "confidence": 0.6,
            "limitations": [
                "Confidence is assessed heuristically from data characteristics.",
                "Domain context is not incorporated.",
            ],
            "capability_used": "data_quality + model_evaluation",
        }

    def _answer_general_question(
        self,
        question: str,
        dataframe: pd.DataFrame,
        question_lower: str,
    ) -> dict[str, Any]:
        profile = self.profiler.profile(dataframe)
        analytics = self.analytics_engine.analyze(dataframe)
        statistics = self.statistical_engine.generate(dataframe)

        evidence = []
        answer_parts = []

        numeric_cols = profile.get("numeric_columns", [])
        for col in numeric_cols[:3]:
            stats = statistics.get("numeric_columns", {}).get(col, {})
            if stats:
                evidence.append(
                    Evidence(
                        evidence_type=EvidenceType.STATISTICAL_RESULT,
                        description=(
                            f"{col}: mean={stats.get('mean', 'N/A')}, "
                            f"std={stats.get('standard_deviation', 'N/A')}"
                        ),
                        source=f"statistics.numeric_columns.{col}",
                        value=stats,
                        confidence=1.0,
                    )
                )
                answer_parts.append(
                    f"{col}: mean={stats.get('mean', 'N/A'):.2f}, "
                    f"std={stats.get('standard_deviation', 'N/A'):.2f}."
                )

        if not answer_parts:
            answer = (
                "I analyzed the dataset but could not generate a specific "
                "answer. Try asking about correlations, predictions, "
                "forecasts, or optimization."
            )
        else:
            answer = (
                "Here is what the data shows: " + " ".join(answer_parts)
            )

        return {
            "question": question,
            "answer": answer,
            "evidence": self._serialize_evidence(evidence),
            "confidence": 0.5,
            "limitations": [
                "General questions produce summary statistics only.",
                "More specific questions yield more precise answers.",
            ],
            "capability_used": "descriptive_statistics",
        }

    def _serialize_evidence(self, evidence: list[Evidence]) -> list[dict]:
        return [
            {
                "evidence_type": e.evidence_type.value,
                "description": e.description,
                "source": e.source,
                "value": e.value,
                "confidence": e.confidence,
                "is_heuristic": e.is_heuristic,
            }
            for e in evidence
        ]
