"""
Intelligence Service — Transforms analytical outputs into decision-relevant knowledge.

This is the core intelligence layer. It consumes structured outputs from
analytical engines and produces evidence-backed reasoning, findings,
and recommendations.

Design constraints:
    - Never fabricate evidence, confidence, or impact.
    - Every claim must be traceable to engine output or data.
    - When evidence is insufficient, say so explicitly.
    - Distinguish heuristic from validated findings.
    - Distinguish correlation from causation.
"""

from __future__ import annotations

import pandas as pd

from app.engines.analytics_engine import AnalyticsEngine
from app.engines.discovery_engine import DiscoveryEngine
from app.engines.forecasting_engine import ForecastingEngine
from app.engines.insight_engine import InsightEngine
from app.engines.optimization import OptimizationEngine
from app.engines.predictive_engine import PredictiveEngine
from app.engines.recommendation_engine import RecommendationEngine
from app.engines.statistical_engine import StatisticalEngine
from app.services.dataset_profiler import DatasetProfiler

from .evidence import Evidence, EvidenceType
from .reasoning import ReasoningChain
from .semantic_resolver import SemanticResolver


class IntelligenceService:
    """
    Transforms raw analytical results into decision-relevant intelligence.

    This service replaces the old IntelligenceEngine. Instead of
    producing a deterministic health score, it synthesizes actual
    engine outputs into structured findings with evidence chains.
    """

    def __init__(self) -> None:
        self.profiler = DatasetProfiler()
        self.statistical_engine = StatisticalEngine()
        self.analytics_engine = AnalyticsEngine()
        self.predictive_engine = PredictiveEngine()
        self.forecasting_engine = ForecastingEngine()
        self.optimization_engine = OptimizationEngine()
        self.discovery_engine = DiscoveryEngine()
        self.insight_engine = InsightEngine()
        self.recommendation_engine = RecommendationEngine()
        self.semantic_resolver = SemanticResolver()

    def synthesize(
        self,
        dataframe: pd.DataFrame,
        profile: dict,
        statistics: dict,
        analytics: dict,
        discoveries: dict,
        predictive: dict,
        forecasting: dict,
        optimization: dict,
    ) -> dict:
        """
        Synthesize intelligence from pre-computed engine outputs.

        This method does not run any engines. It consumes their outputs
        and produces evidence-backed reasoning chains and an executive
        summary.

        Args:
            dataframe: The source dataset.
            profile: Output of DatasetProfiler.profile().
            statistics: Output of StatisticalEngine.generate().
            analytics: Output of AnalyticsEngine.analyze().
            discoveries: Output of DiscoveryEngine.discover().
            predictive: Output of PredictiveEngine.predict().
            forecasting: Output of ForecastingEngine.forecast().
            optimization: Output of OptimizationEngine.optimize().

        Returns:
            A dict containing executive_summary, reasoning_chains,
            evidence_registry, and report.
        """
        semantic_map = self.semantic_resolver.resolve_dataframe(dataframe)

        evidence_registry = self._collect_evidence(
            dataframe=dataframe,
            profile=profile,
            statistics=statistics,
            analytics=analytics,
            discoveries=discoveries,
            predictive=predictive,
            forecasting=forecasting,
            optimization=optimization,
            semantic_map=semantic_map,
        )

        reasoning_chains = self._build_reasoning_chains(
            dataframe=dataframe,
            profile=profile,
            statistics=statistics,
            analytics=analytics,
            discoveries=discoveries,
            predictive=predictive,
            forecasting=forecasting,
            optimization=optimization,
            evidence_registry=evidence_registry,
            semantic_map=semantic_map,
        )

        executive_summary = self._build_executive_summary(
            profile=profile,
            analytics=analytics,
            predictive=predictive,
            forecasting=forecasting,
            optimization=optimization,
            discoveries=discoveries,
            reasoning_chains=reasoning_chains,
        )

        report = self._build_report(
            profile=profile,
            executive_summary=executive_summary,
            analytics=analytics,
            recommendations={},
            reasoning_chains=reasoning_chains,
        )

        return {
            "executive_summary": executive_summary,
            "reasoning_chains": self._serialize_chains(reasoning_chains),
            "evidence_registry": self._serialize_evidence(evidence_registry),
            "report": report,
        }

    def _collect_evidence(
        self,
        dataframe: pd.DataFrame,
        profile: dict,
        statistics: dict,
        analytics: dict,
        discoveries: dict,
        predictive: dict,
        forecasting: dict,
        optimization: dict,
        semantic_map: dict[str, dict | None] | None = None,
    ) -> list[Evidence]:
        """Collect evidence from all analytical outputs."""
        registry: list[Evidence] = []

        registry.extend(self._evidence_from_profile(profile))
        registry.extend(self._evidence_from_statistics(statistics))
        registry.extend(self._evidence_from_analytics(analytics))
        registry.extend(self._evidence_from_predictive(predictive))
        registry.extend(self._evidence_from_forecasting(forecasting))
        registry.extend(self._evidence_from_optimization(optimization))
        registry.extend(self._evidence_from_semantics(semantic_map or {}))

        return registry

    def _evidence_from_profile(self, profile: dict) -> list[Evidence]:
        evidence = []
        evidence.append(
            Evidence(
                evidence_type=EvidenceType.SOURCE_OBSERVATION,
                description=f"Dataset contains {profile['rows']} rows and {profile['columns']} columns.",
                source="dataset_profile",
                value={"rows": profile["rows"], "columns": profile["columns"]},
                confidence=1.0,
            )
        )
        if profile["missing_values"] > 0:
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.SOURCE_OBSERVATION,
                    description=f"{profile['missing_values']} missing values detected across the dataset.",
                    source="dataset_profile.missing_values",
                    value=profile["missing_values"],
                    confidence=1.0,
                )
            )
        else:
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.SOURCE_OBSERVATION,
                    description="No missing values detected.",
                    source="dataset_profile.missing_values",
                    value=0,
                    confidence=1.0,
                )
            )
        return evidence

    def _evidence_from_statistics(self, statistics: dict) -> list[Evidence]:
        evidence = []
        for col_name, stats in statistics.get("numeric_columns", {}).items():
            if stats.get("mean") is not None:
                evidence.append(
                    Evidence(
                        evidence_type=EvidenceType.STATISTICAL_RESULT,
                        description=f"Mean of {col_name} is {stats['mean']:.2f}.",
                        source=f"statistics.numeric_columns.{col_name}.mean",
                        value=stats["mean"],
                        confidence=1.0,
                    )
                )
        return evidence

    def _evidence_from_analytics(self, analytics: dict) -> list[Evidence]:
        evidence = []
        for item in analytics.get("strongest_correlations", [])[:5]:
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.CORRELATION,
                    description=(
                        f"Correlation between {item['column_1']} and "
                        f"{item['column_2']} is {item['correlation']:.3f}."
                    ),
                    source=f"analytics.correlation_matrix",
                    value=item,
                    confidence=1.0,
                )
            )
        return evidence

    def _evidence_from_predictive(self, predictive: dict) -> list[Evidence]:
        evidence = []
        if not predictive.get("available"):
            return evidence

        for feature in predictive.get("top_features", [])[:5]:
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.FEATURE_IMPORTANCE,
                    description=(
                        f"Feature {feature['feature']} has importance "
                        f"{feature['importance']:.4f}."
                    ),
                    source="predictive.top_features",
                    value=feature,
                    confidence=predictive.get("target_confidence", 0.0) / 100.0,
                )
            )

        for metric, value in predictive.get("metrics", {}).items():
            if isinstance(value, (int, float)):
                evidence.append(
                    Evidence(
                        evidence_type=EvidenceType.MODEL_METRIC,
                        description=f"Model {metric} is {value}.",
                        source=f"predictive.metrics.{metric}",
                        value=value,
                        confidence=1.0,
                    )
                )
        return evidence

    def _evidence_from_forecasting(self, forecasting: dict) -> list[Evidence]:
        evidence = []
        if not forecasting.get("available"):
            return evidence

        evidence.append(
            Evidence(
                evidence_type=EvidenceType.FORECAST_VALUE,
                description=(
                    f"Forecast for {forecasting.get('target', 'unknown')} "
                    f"using {forecasting.get('method', 'unknown')}."
                ),
                source="forecasting.method",
                value=forecasting.get("method"),
                confidence=forecasting.get("target_confidence", 0.0) / 100.0,
            )
        )

        forecast_items = forecasting.get("forecast", [])[:3]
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
        return evidence

    def _evidence_from_optimization(self, optimization: dict) -> list[Evidence]:
        evidence = []
        solution = optimization.get("solution", {})
        if not solution.get("success"):
            return evidence

        for var_name, var_value in solution.get(
            "decision_variables", {}
        ).items():
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.OPTIMIZATION_VARIABLE,
                    description=(
                        f"Optimal value for {var_name} is {var_value:.4f}."
                    ),
                    source=f"optimization.solution.decision_variables.{var_name}",
                    value=var_value,
                    confidence=optimization.get("readiness", {}).get(
                        "score", 0.0
                    ),
                )
            )

        objective = optimization.get("objective", {})
        if objective.get("objective"):
            evidence.append(
                Evidence(
                    evidence_type=EvidenceType.OPTIMIZATION_OBJECTIVE,
                    description=(
                        f"Optimization objective: {objective['direction']} "
                        f"{objective['objective']}."
                    ),
                    source="optimization.objective",
                    value=objective,
                    confidence=objective.get("confidence", 0.0) / 100.0,
                )
            )
        return evidence

    def _evidence_from_semantics(
        self,
        semantic_map: dict[str, dict | None],
    ) -> list[Evidence]:
        """Collect evidence from semantic resolution."""
        evidence = []
        for column, concept in semantic_map.items():
            if concept:
                evidence.append(
                    Evidence(
                        evidence_type=EvidenceType.BUSINESS_RULE,
                        description=(
                            f"Column '{column}' resolves to business concept "
                            f"'{concept['concept_name']}' "
                            f"({concept['semantic_type']})."
                        ),
                        source=f"knowledge.semantic_resolver.{column}",
                        value=concept,
                        confidence=concept.get("confidence", 1.0),
                    )
                )
        return evidence

    def _build_reasoning_chains(
        self,
        dataframe: pd.DataFrame,
        profile: dict,
        statistics: dict,
        analytics: dict,
        discoveries: dict,
        predictive: dict,
        forecasting: dict,
        optimization: dict,
        evidence_registry: list[Evidence],
        semantic_map: dict[str, dict | None] | None = None,
    ) -> list[ReasoningChain]:
        """Build reasoning chains from analytical outputs."""
        chains = []

        chains.extend(self._quality_reasoning(profile, evidence_registry))
        chains.extend(self._correlation_reasoning(analytics, evidence_registry))
        chains.extend(self._prediction_reasoning(predictive, evidence_registry))
        chains.extend(self._forecasting_reasoning(forecasting, evidence_registry))
        chains.extend(self._optimization_reasoning(optimization, evidence_registry))

        return chains

    def _quality_reasoning(
        self, profile: dict, evidence: list[Evidence]
    ) -> list[ReasoningChain]:
        chains = []
        missing = profile.get("missing_values", 0)
        total_cells = profile.get("rows", 0) * profile.get("columns", 0)
        completeness = (
            ((total_cells - missing) / total_cells * 100)
            if total_cells > 0
            else 0.0
        )

        quality_evidence = [e for e in evidence if "missing" in e.source]
        if not quality_evidence:
            quality_evidence = [
                Evidence(
                    evidence_type=EvidenceType.SOURCE_OBSERVATION,
                    description="Dataset quality assessed.",
                    source="dataset_profile",
                    value={"completeness": completeness},
                    confidence=1.0,
                )
            ]

        if missing == 0:
            chains.append(
                ReasoningChain(
                    observation="The dataset is complete with no missing values.",
                    evidence=quality_evidence,
                    interpretation=(
                        f"Data completeness is {completeness:.1f}%. "
                        "No imputation is required before analysis."
                    ),
                    implication=(
                        "Analysis results are based on the full dataset. "
                        "No bias from missing-value imputation is present."
                    ),
                    recommendation=(
                        "Dataset is ready for advanced analytics and "
                        "machine learning without data cleaning."
                    ),
                    confidence=1.0,
                    is_causal=False,
                    limitations=(),
                )
            )
        else:
            chains.append(
                ReasoningChain(
                    observation=f"The dataset contains {missing} missing values.",
                    evidence=quality_evidence,
                    interpretation=(
                        f"Data completeness is {completeness:.1f}%. "
                        f"{missing} cells require attention."
                    ),
                    implication=(
                        "Missing values may bias analysis results if not "
                        "handled appropriately."
                    ),
                    recommendation=(
                        "Investigate missing-value patterns and apply "
                        "appropriate imputation or removal before modeling."
                    ),
                    confidence=0.9,
                    is_causal=False,
                    limitations=(
                        "Missingness mechanism (MCAR, MAR, MNAR) not determined.",
                    ),
                )
            )
        return chains

    def _correlation_reasoning(
        self, analytics: dict, evidence: list[Evidence]
    ) -> list[ReasoningChain]:
        chains = []
        corr_evidence = [
            e for e in evidence if e.evidence_type == EvidenceType.CORRELATION
        ][:3]

        for item in analytics.get("strongest_correlations", [])[:3]:
            corr_value = item["correlation"]
            strength = "strong" if abs(corr_value) >= 0.7 else "moderate"
            direction = "positive" if corr_value > 0 else "negative"

            chains.append(
                ReasoningChain(
                    observation=(
                        f"A {strength} {direction} relationship exists "
                        f"between {item['column_1']} and "
                        f"{item['column_2']} (r={corr_value:.3f})."
                    ),
                    evidence=[
                        e
                        for e in corr_evidence
                        if item["column_1"] in e.description
                        and item["column_2"] in e.description
                    ]
                    or [
                        Evidence(
                            evidence_type=EvidenceType.CORRELATION,
                            description=(
                                f"Correlation between {item['column_1']} "
                                f"and {item['column_2']} is {corr_value:.3f}."
                            ),
                            source="analytics.correlation_matrix",
                            value=item,
                            confidence=1.0,
                        )
                    ],
                    interpretation=(
                        f"As {item['column_1']} changes, {item['column_2']} "
                        f"tends to change in a {direction} direction. "
                        f"The relationship explains "
                        f"{(corr_value ** 2 * 100):.1f}% of shared variance."
                    ),
                    implication=(
                        f"{item['column_1']} may be a useful predictor of "
                        f"{item['column_2']}, but correlation does not "
                        f"imply causation."
                    ),
                    recommendation=(
                        f"Consider {item['column_1']} as a potential "
                        f"feature when predicting {item['column_2']}. "
                        f"Validate causality with domain knowledge or "
                        f"controlled experiments."
                    ),
                    confidence=0.8,
                    is_causal=False,
                    limitations=(
                        "Correlation does not imply causation. "
                        "Confounding variables may explain the relationship.",
                    ),
                )
            )
        return chains

    def _prediction_reasoning(
        self, predictive: dict, evidence: list[Evidence]
    ) -> list[ReasoningChain]:
        chains = []
        if not predictive.get("available"):
            return chains

        target = predictive.get("target", "unknown")
        problem_type = predictive.get("problem_type", "unknown")
        model = predictive.get("model", "unknown")
        metrics = predictive.get("metrics", {})

        model_evidence = [
            e
            for e in evidence
            if e.evidence_type == EvidenceType.MODEL_METRIC
        ]

        primary_metric = None
        if problem_type == "Classification" and "accuracy" in metrics:
            primary_metric = f"accuracy={metrics['accuracy']:.3f}"
        elif problem_type == "Regression" and "r2_score" in metrics:
            primary_metric = f"R²={metrics['r2_score']:.3f}"

        confidence = 0.7
        model_quality = "unknown"
        if primary_metric:
            try:
                metric_value = float(primary_metric.split("=")[1])
                if metric_value < 0.0:
                    model_quality = "negative"
                    confidence = 0.2
                elif metric_value < 0.3:
                    model_quality = "weak"
                    confidence = 0.3
                elif metric_value < 0.6:
                    model_quality = "moderate"
                    confidence = 0.5
                elif metric_value < 0.8:
                    model_quality = "good"
                    confidence = 0.7
                else:
                    model_quality = "strong"
                    confidence = min(0.95, 0.7 + metric_value * 0.2)
            except (ValueError, IndexError):
                pass

        if model_quality == "negative":
            interpretation = (
                f"The model achieved {primary_metric or 'evaluation metrics'} "
                f"on held-out test data. "
                f"This negative score indicates the model performs worse "
                f"than simply predicting the mean. "
                f"Target selection confidence: "
                f"{predictive.get('target_confidence', 0)}%."
            )
            implication = (
                f"The model is NOT suitable for predicting {target}. "
                f"A negative score means the model actively misleads. "
                f"Consider alternative targets, additional features, "
                f"or non-linear models."
            )
            recommendation = (
                f"Do not use this model for prediction. "
                f"Re-evaluate target selection, feature engineering, "
                f"or model choice before deployment."
            )
        elif model_quality == "weak":
            interpretation = (
                f"The model achieved {primary_metric or 'evaluation metrics'} "
                f"on held-out test data. "
                f"This weak score indicates limited predictive power. "
                f"Target selection confidence: "
                f"{predictive.get('target_confidence', 0)}%."
            )
            implication = (
                f"The model has very limited ability to predict {target} "
                f"based on the available features. "
                f"Results should be interpreted with significant caution."
            )
            recommendation = (
                f"Use the model only as a rough guide, not for decision-making. "
                f"Collect more data or engineer stronger features."
            )
        else:
            interpretation = (
                f"The model achieved {primary_metric or 'evaluation metrics'} "
                f"on held-out test data. "
                f"Target selection confidence: "
                f"{predictive.get('target_confidence', 0)}%."
            )
            implication = (
                f"The model can {'reliably' if confidence > 0.7 else 'partially'} "
                f"predict {target} based on the available features."
            )
            recommendation = (
                f"Use the model for prediction with {'high' if confidence > 0.7 else 'moderate'} "
                f"confidence. Monitor performance on new data."
            )

        chains.append(
            ReasoningChain(
                observation=(
                    f"A {model} model was trained to predict {target} "
                    f"({problem_type})."
                ),
                evidence=model_evidence
                or [
                    Evidence(
                        evidence_type=EvidenceType.MODEL_METRIC,
                        description=f"Model performance metrics: {metrics}",
                        source="predictive.metrics",
                        value=metrics,
                        confidence=confidence,
                    )
                ],
                interpretation=interpretation,
                implication=implication,
                recommendation=recommendation,
                confidence=confidence,
                is_causal=False,
                limitations=(
                    "Model performance reflects historical patterns. "
                    "Future performance may differ if data distribution shifts."
                ),
            )
        )
        return chains

    def _forecasting_reasoning(
        self, forecasting: dict, evidence: list[Evidence]
    ) -> list[ReasoningChain]:
        chains = []
        if not forecasting.get("available"):
            return chains

        target = forecasting.get("target", "unknown")
        method = forecasting.get("method", "unknown")
        rmse = forecasting.get("forecast_rmse")
        forecast = forecasting.get("forecast", [])

        forecast_evidence = [
            e
            for e in evidence
            if e.evidence_type == EvidenceType.FORECAST_VALUE
        ]

        chains.append(
            ReasoningChain(
                observation=(
                    f"A {method} forecast was produced for {target} "
                    f"with {len(forecast)} future periods."
                ),
                evidence=forecast_evidence
                or [
                    Evidence(
                        evidence_type=EvidenceType.FORECAST_VALUE,
                        description=f"Forecast produced using {method}.",
                        source="forecasting.method",
                        value=method,
                        confidence=0.7,
                        is_heuristic=True,
                    )
                ],
                interpretation=(
                    f"Historical data was modeled with {method}. "
                    f"Forecast RMSE: {rmse:.2f}." if rmse else "Forecast produced."
                ),
                implication=(
                    "The forecast provides a baseline expectation. "
                    "Actual values may vary within the estimated bounds."
                ),
                recommendation=(
                    "Use the forecast for planning with appropriate caution. "
                    "Update the forecast as new data becomes available."
                ),
                confidence=0.7,
                is_causal=False,
                limitations=(
                    "Forecast assumes historical patterns continue. "
                    "Structural breaks or external shocks are not modeled.",
                ),
            )
        )
        return chains

    def _optimization_reasoning(
        self, optimization: dict, evidence: list[Evidence]
    ) -> list[ReasoningChain]:
        chains = []
        solution = optimization.get("solution", {})
        if not solution.get("success"):
            return chains

        objective = optimization.get("objective", {})
        readiness = optimization.get("readiness", {})

        opt_evidence = [
            e
            for e in evidence
            if e.evidence_type == EvidenceType.OPTIMIZATION_OBJECTIVE
            or e.evidence_type == EvidenceType.OPTIMIZATION_VARIABLE
        ]

        chains.append(
            ReasoningChain(
                observation=(
                    f"Optimization found an optimal solution for "
                    f"{objective.get('direction', 'unknown')} "
                    f"{objective.get('objective', 'unknown')}."
                ),
                evidence=opt_evidence
                or [
                    Evidence(
                        evidence_type=EvidenceType.OPTIMIZATION_OBJECTIVE,
                        description="Optimization objective identified.",
                        source="optimization.objective",
                        value=objective,
                        confidence=readiness.get("score", 0.0),
                    )
                ],
                interpretation=(
                    f"The solver identified decision variable values that "
                    f"{objective.get('direction', 'optimize')} "
                    f"{objective.get('objective', 'the objective')} "
                    f"subject to detected constraints. "
                    f"Readiness score: {readiness.get('score', 0.0):.0%}."
                ),
                implication=(
                    "The optimization is based on keyword-based objective "
                    "detection and heuristic constraint modeling. Results "
                    "should be validated with domain experts before deployment."
                ),
                recommendation=(
                    "Review the optimization assumptions and constraints "
                    "with operational stakeholders. Adjust constraints if "
                    "they do not reflect actual business limits."
                ),
                confidence=readiness.get("score", 0.0),
                is_causal=False,
                limitations=(
                    "Objective and constraints were detected heuristically. "
                    "The mathematical optimum may not match business optimum.",
                ),
            )
        )
        return chains

    def _build_overview(self, profile: dict, executive_summary: dict) -> dict:
        """Build dataset overview with honest quality assessment."""
        rows = profile.get("rows", 0)
        columns = profile.get("columns", 0)
        missing = profile.get("missing_values", 0)
        duplicates = profile.get("duplicate_rows", 0)

        total_cells = rows * columns if rows and columns else 0
        completeness = (
            ((total_cells - missing) / total_cells) * 100
            if total_cells > 0
            else 0.0
        )

        health_score = max(0, min(100, round(100 - (missing * 2) - (duplicates * 5))))

        if health_score >= 90:
            assessment = "Excellent"
        elif health_score >= 75:
            assessment = "Good"
        elif health_score >= 60:
            assessment = "Fair"
        else:
            assessment = "Poor"

        return {
            "health_score": health_score,
            "assessment": assessment,
            "rows": rows,
            "columns": columns,
            "missing_values": missing,
            "duplicate_rows": duplicates,
            "memory_usage_kb": profile.get("memory_usage_kb", 0.0),
            "numeric_columns": profile.get("numeric_columns", []),
            "categorical_columns": profile.get("categorical_columns", []),
            "completeness_percent": round(completeness, 2),
        }

    def _build_executive_summary(
        self,
        profile: dict,
        analytics: dict,
        predictive: dict,
        forecasting: dict,
        optimization: dict,
        discoveries: dict,
        reasoning_chains: list[ReasoningChain],
    ) -> dict:
        """Build an evidence-backed executive summary."""
        rows = profile.get("rows", 0)
        columns = profile.get("columns", 0)
        missing = profile.get("missing_values", 0)
        duplicates = profile.get("duplicate_rows", 0)

        health_score = max(0, min(100, round(100 - (missing * 2) - (duplicates * 5))))
        if health_score >= 90:
            assessment = "Excellent"
        elif health_score >= 75:
            assessment = "Good"
        elif health_score >= 60:
            assessment = "Fair"
        else:
            assessment = "Poor"

        key_findings = []
        for chain in reasoning_chains[:5]:
            key_findings.append(
                {
                    "observation": chain.observation,
                    "confidence": chain.confidence,
                    "is_causal": chain.is_causal,
                    "is_heuristic": any(
                        e.is_heuristic for e in chain.evidence
                    ),
                }
            )

        capabilities_available = []
        if predictive.get("available"):
            capabilities_available.append("predictive_modeling")
        if forecasting.get("available"):
            capabilities_available.append("forecasting")
        if optimization.get("solution", {}).get("success"):
            capabilities_available.append("optimization")

        correlations = analytics.get("strongest_correlations", [])
        if correlations:
            capabilities_available.append("correlation_analysis")

        return {
            "dataset_health_score": health_score,
            "overall_assessment": assessment,
            "completeness_percent": round(
                ((rows * columns - missing) / (rows * columns) * 100)
                if (rows and columns)
                else 0.0,
                2,
            ),
            "ready_for_machine_learning": len(profile.get("numeric_columns", [])) > 0,
            "key_findings": key_findings,
            "capabilities_available": capabilities_available,
            "reasoning_count": len(reasoning_chains),
            "recommendations": [
                "Dataset is ready for advanced analytics."
                if missing == 0
                else "Address missing values before advanced modeling."
            ],
        }

    def _build_report(
        self,
        profile: dict,
        executive_summary: dict,
        analytics: dict,
        recommendations: dict,
        reasoning_chains: list[ReasoningChain],
    ) -> dict:
        """Build a structured executive report."""
        return {
            "title": "ASTERION EXECUTIVE INTELLIGENCE REPORT",
            "overview": {
                "rows": profile.get("rows", 0),
                "columns": profile.get("columns", 0),
                "dataset_health_score": executive_summary.get(
                    "dataset_health_score"
                ),
                "overall_assessment": executive_summary.get(
                    "overall_assessment"
                ),
                "machine_learning_ready": executive_summary.get(
                    "ready_for_machine_learning"
                ),
            },
            "data_quality": {
                "missing_values": profile.get("missing_values", 0),
                "duplicate_rows": profile.get("duplicate_rows", 0),
                "completeness_percent": executive_summary.get(
                    "completeness_percent"
                ),
            },
            "dataset_structure": {
                "numeric_columns": profile.get("numeric_columns", []),
                "categorical_columns": profile.get("categorical_columns", []),
                "data_types": profile.get("data_types", {}),
            },
            "analytics": analytics,
            "reasoning_chains": [
                {
                    "observation": chain.observation,
                    "interpretation": chain.interpretation,
                    "implication": chain.implication,
                    "recommendation": chain.recommendation,
                    "confidence": chain.confidence,
                    "is_causal": chain.is_causal,
                    "is_heuristic": any(
                        e.is_heuristic for e in chain.evidence
                    ),
                }
                for chain in reasoning_chains
            ],
            "recommendations": recommendations,
        }

    def _build_visualizations(self, dataframe: pd.DataFrame) -> dict:
        """Build visualization metadata."""
        numeric_columns = (
            dataframe.select_dtypes(include="number").columns.tolist()
        )
        categorical_columns = (
            dataframe.select_dtypes(exclude="number").columns.tolist()
        )

        histograms = []
        boxplots = []
        bar_charts = []
        scatter_plots = []
        correlation_heatmap = None

        for column in numeric_columns:
            histograms.append(column)
            boxplots.append(column)

        for column in categorical_columns:
            bar_charts.append(column)

        if len(numeric_columns) >= 2:
            for i in range(len(numeric_columns)):
                for j in range(i + 1, len(numeric_columns)):
                    scatter_plots.append(
                        {"x": numeric_columns[i], "y": numeric_columns[j]}
                    )
            correlation_heatmap = {"columns": numeric_columns}

        return {
            "histograms": histograms,
            "boxplots": boxplots,
            "bar_charts": bar_charts,
            "scatter_plots": scatter_plots,
            "correlation_heatmap": correlation_heatmap,
        }

    def _serialize_chains(
        self, chains: list[ReasoningChain]
    ) -> list[dict]:
        """Serialize reasoning chains for API response."""
        return [
            {
                "observation": chain.observation,
                "evidence": [
                    {
                        "evidence_type": e.evidence_type.value,
                        "description": e.description,
                        "source": e.source,
                        "value": e.value,
                        "confidence": e.confidence,
                        "is_heuristic": e.is_heuristic,
                    }
                    for e in chain.evidence
                ],
                "interpretation": chain.interpretation,
                "implication": chain.implication,
                "recommendation": chain.recommendation,
                "confidence": chain.confidence,
                "is_causal": chain.is_causal,
                "limitations": list(chain.limitations),
            }
            for chain in chains
        ]

    def _serialize_evidence(self, evidence: list[Evidence]) -> list[dict]:
        """Serialize evidence registry for API response."""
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
