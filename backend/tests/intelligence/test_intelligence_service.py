"""
Tests for the Intelligence Layer.

These tests verify that the intelligence layer produces evidence-backed,
honest outputs and does not fabricate results.
"""

import pandas as pd
import pytest

from app.intelligence.evidence import Evidence, EvidenceType
from app.intelligence.reasoning import ReasoningChain
from app.intelligence.intelligence_service import IntelligenceService
from app.intelligence.question_answering import QuestionAnswerer


@pytest.fixture
def sample_df():
    return pd.read_csv("sample_data/employees.csv")


@pytest.fixture
def intelligence_service():
    return IntelligenceService()


@pytest.fixture
def question_answerer():
    return QuestionAnswerer()


class TestEvidence:
    """Tests for the Evidence value object."""

    def test_create_valid_evidence(self):
        evidence = Evidence(
            evidence_type=EvidenceType.STATISTICAL_RESULT,
            description="Mean salary is 63200.",
            source="statistics.numeric_columns.Salary.mean",
            value=63200.0,
            confidence=1.0,
        )
        assert evidence.evidence_type == EvidenceType.STATISTICAL_RESULT
        assert evidence.confidence == 1.0
        assert evidence.is_heuristic is False

    def test_evidence_requires_description(self):
        with pytest.raises(ValueError):
            Evidence(
                evidence_type=EvidenceType.STATISTICAL_RESULT,
                description="",
                source="test",
            )

    def test_evidence_requires_source(self):
        with pytest.raises(ValueError):
            Evidence(
                evidence_type=EvidenceType.STATISTICAL_RESULT,
                description="test",
                source="",
            )

    def test_evidence_confidence_range(self):
        with pytest.raises(ValueError):
            Evidence(
                evidence_type=EvidenceType.STATISTICAL_RESULT,
                description="test",
                source="test",
                confidence=1.5,
            )

    def test_evidence_heuristic_flag(self):
        evidence = Evidence(
            evidence_type=EvidenceType.HEURISTIC,
            description="Heuristic finding.",
            source="test",
            is_heuristic=True,
        )
        assert evidence.is_heuristic is True


class TestReasoningChain:
    """Tests for the ReasoningChain value object."""

    def test_create_valid_chain(self):
        chain = ReasoningChain(
            observation="Salary varies across departments.",
            evidence=[
                Evidence(
                    evidence_type=EvidenceType.STATISTICAL_RESULT,
                    description="Mean salary by department.",
                    source="test",
                )
            ],
            interpretation="Different departments have different salary levels.",
            implication="Department is a significant factor in salary.",
            recommendation="Investigate department-level salary policies.",
            confidence=0.8,
            is_causal=False,
        )
        assert chain.observation == "Salary varies across departments."
        assert len(chain.evidence) == 1
        assert chain.confidence == 0.8
        assert chain.is_causal is False

    def test_chain_requires_evidence(self):
        with pytest.raises(ValueError):
            ReasoningChain(
                observation="test",
                evidence=[],
                interpretation="test",
                implication="test",
                recommendation="test",
            )

    def test_chain_confidence_range(self):
        with pytest.raises(ValueError):
            ReasoningChain(
                observation="test",
                evidence=[Evidence(
                    evidence_type=EvidenceType.SOURCE_OBSERVATION,
                    description="test",
                    source="test",
                )],
                interpretation="test",
                implication="test",
                recommendation="test",
                confidence=1.5,
            )


class TestIntelligenceService:
    """Tests for the IntelligenceService."""

    def test_synthesize_produces_reasoning_chains(self, intelligence_service, sample_df):
        profile = {
            "rows": len(sample_df),
            "columns": len(sample_df.columns),
            "missing_values": int(sample_df.isna().sum().sum()),
            "duplicate_rows": int(sample_df.duplicated().sum()),
            "numeric_columns": sample_df.select_dtypes(include="number").columns.tolist(),
            "categorical_columns": sample_df.select_dtypes(exclude="number").columns.tolist(),
            "memory_usage_kb": 0.79,
            "data_types": {c: str(dtype) for c, dtype in sample_df.dtypes.items()},
        }
        statistics = {}
        analytics = {"strongest_correlations": []}
        discoveries = {
            "potential_primary_keys": [],
            "datetime_columns": [],
            "high_cardinality_columns": [],
            "constant_columns": [],
            "categorical_columns": [],
            "numeric_columns": [],
            "binary_columns": [],
            "target_candidates": [],
            "identifier_columns": [],
            "percentage_missing": {},
        }
        predictive = {"available": False}
        forecasting = {"available": False}
        optimization = {
            "readiness": {"ready": False, "score": 0.0, "reasons": [], "summary": "Not ready"},
            "solution": {"success": False},
            "objective": {},
        }

        result = intelligence_service.synthesize(
            dataframe=sample_df,
            profile=profile,
            statistics=statistics,
            analytics=analytics,
            discoveries=discoveries,
            predictive=predictive,
            forecasting=forecasting,
            optimization=optimization,
        )

        assert "executive_summary" in result
        assert "reasoning_chains" in result
        assert "evidence_registry" in result
        assert "report" in result
        assert len(result["reasoning_chains"]) > 0
        assert len(result["evidence_registry"]) > 0

    def test_synthesize_does_not_fabricate_evidence(
        self, intelligence_service, sample_df
    ):
        profile = {
            "rows": len(sample_df),
            "columns": len(sample_df.columns),
            "missing_values": 0,
            "duplicate_rows": 0,
            "numeric_columns": [],
            "categorical_columns": [],
            "memory_usage_kb": 0.79,
            "data_types": {},
        }

        result = intelligence_service.synthesize(
            dataframe=sample_df,
            profile=profile,
            statistics={},
            analytics={"strongest_correlations": []},
            discoveries={
                "potential_primary_keys": [],
                "datetime_columns": [],
                "high_cardinality_columns": [],
                "constant_columns": [],
                "categorical_columns": [],
                "numeric_columns": [],
                "binary_columns": [],
                "target_candidates": [],
                "identifier_columns": [],
                "percentage_missing": {},
            },
            predictive={"available": False},
            forecasting={"available": False},
            optimization={
                "readiness": {"ready": False, "score": 0.0, "reasons": [], "summary": "Not ready"},
                "solution": {"success": False},
                "objective": {},
            },
        )

        for chain in result["reasoning_chains"]:
            assert chain["observation"], "Chain must have an observation"
            assert len(chain["evidence"]) > 0, "Chain must have evidence"
            assert chain["interpretation"], "Chain must have interpretation"
            assert chain["implication"], "Chain must have implication"
            assert chain["recommendation"], "Chain must have recommendation"

    def test_executive_summary_has_key_findings(
        self, intelligence_service, sample_df
    ):
        profile = {
            "rows": len(sample_df),
            "columns": len(sample_df.columns),
            "missing_values": 0,
            "duplicate_rows": 0,
            "numeric_columns": ["Salary", "Age"],
            "categorical_columns": ["Name", "Department"],
            "memory_usage_kb": 0.79,
            "data_types": {},
        }

        result = intelligence_service.synthesize(
            dataframe=sample_df,
            profile=profile,
            statistics={},
            analytics={"strongest_correlations": []},
            discoveries={
                "potential_primary_keys": [],
                "datetime_columns": [],
                "high_cardinality_columns": [],
                "constant_columns": [],
                "categorical_columns": [],
                "numeric_columns": [],
                "binary_columns": [],
                "target_candidates": [],
                "identifier_columns": [],
                "percentage_missing": {},
            },
            predictive={"available": False},
            forecasting={"available": False},
            optimization={
                "readiness": {"ready": False, "score": 0.0, "reasons": [], "summary": "Not ready"},
                "solution": {"success": False},
                "objective": {},
            },
        )

        summary = result["executive_summary"]
        assert "key_findings" in summary
        assert "capabilities_available" in summary
        assert "reasoning_count" in summary


class TestQuestionAnswerer:
    """Tests for the QuestionAnswerer."""

    def test_answer_empty_question(self, question_answerer, sample_df):
        result = question_answerer.answer("", sample_df)
        assert result["confidence"] == 0.0
        assert "Please provide a question" in result["answer"]

    def test_answer_why_question(self, question_answerer, sample_df):
        result = question_answerer.answer(
            "Why did salary change?", sample_df
        )
        assert "answer" in result
        assert "evidence" in result
        assert "confidence" in result
        assert "limitations" in result

    def test_answer_forecast_question_no_date_column(
        self, question_answerer, sample_df
    ):
        result = question_answerer.answer(
            "What will happen next month?", sample_df
        )
        assert "Cannot produce a forecast" in result["answer"]
        assert result["capability_used"] == "forecasting"

    def test_answer_optimization_question_not_ready(
        self, question_answerer, sample_df
    ):
        result = question_answerer.answer(
            "Can we improve profit?", sample_df
        )
        assert "answer" in result
        assert "evidence" in result

    def test_answer_general_question(self, question_answerer, sample_df):
        result = question_answerer.answer(
            "Tell me about the data", sample_df
        )
        assert "answer" in result
        assert len(result["answer"]) > 0

    def test_answer_includes_limitations(self, question_answerer, sample_df):
        result = question_answerer.answer(
            "Why did revenue decline?", sample_df
        )
        assert len(result["limitations"]) > 0
        for limitation in result["limitations"]:
            assert len(limitation) > 0

    def test_answer_forecast_question_with_date_column(
        self, question_answerer
    ):
        df_ts = pd.read_csv("sample_data/sales_timeseries.csv")
        result = question_answerer.answer(
            "What is likely to happen next?", df_ts
        )
        assert result["capability_used"] == "forecasting"
        assert "Forecast" in result["answer"]
        assert len(result["evidence"]) > 0

    def test_prediction_reasoning_handles_negative_r2(
        self, intelligence_service
    ):
        df = pd.DataFrame({
            "a": range(10),
            "b": range(10, 20),
            "target": range(100, 110),
        })
        profile = {"rows": 10, "columns": 3, "missing_values": 0}
        statistics = {"numeric_columns": {}, "categorical_columns": {}}
        analytics = {"correlation_matrix": {}, "strongest_correlations": []}
        discoveries = {"target_candidates": ["target"], "identifier_columns": []}
        predictive = {
            "available": True,
            "target": "target",
            "problem_type": "Regression",
            "model": "RandomForestRegressor",
            "metrics": {"r2_score": -0.155, "sample_size": 5, "evaluated_on_training_data": True},
            "top_features": [],
            "target_confidence": 50,
            "target_reasoning": [],
            "target_rankings": [],
        }
        forecasting = {"available": False, "reason": "No datetime column"}
        optimization = {
            "readiness": {"ready": False, "score": 0.0, "reasons": []},
            "solution": {"success": False, "message": "Not ready"},
        }

        chains = intelligence_service._prediction_reasoning(
            predictive, []
        )
        assert len(chains) == 1
        assert chains[0].confidence < 0.5
        assert "NOT suitable" in chains[0].implication
        assert "Do not use" in chains[0].recommendation

    def test_question_answerer_rejects_bad_model_recommendations(
        self, question_answerer
    ):
        df = pd.DataFrame({
            "x": range(20),
            "y": range(20, 40),
            "noise": range(100, 120),
        })
        result = question_answerer.answer(
            "What should management focus on?", df
        )
        if "negative" in result["answer"].lower() or "weak" in result["answer"].lower():
            assert "Do not use this model" in result["answer"] or "weak predictive power" in result["answer"]
        else:
            assert result["confidence"] <= 0.6
