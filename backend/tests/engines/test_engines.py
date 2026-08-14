"""
Tests for core analytical engines.

These tests verify that engines produce correct, honest outputs
and handle edge cases appropriately.
"""

import pandas as pd
import pytest

from app.engines.statistical_engine import StatisticalEngine
from app.engines.analytics_engine import AnalyticsEngine
from app.engines.forecasting_engine import ForecastingEngine
from app.engines.optimization import OptimizationEngine
from app.engines.predictive_engine import PredictiveEngine
from app.engines.discovery_engine import DiscoveryEngine


@pytest.fixture
def sample_df():
    return pd.read_csv("sample_data/employees.csv")


@pytest.fixture
def empty_df():
    return pd.DataFrame()


@pytest.fixture
def numeric_only_df():
    return pd.DataFrame({
        "A": [1.0, 2.0, 3.0, 4.0, 5.0],
        "B": [10.0, 20.0, 30.0, 40.0, 50.0],
    })


@pytest.fixture
def categorical_only_df():
    return pd.DataFrame({
        "Category": ["X", "Y", "X", "Z", "Y"],
        "Label": ["A", "B", "A", "C", "B"],
    })


class TestStatisticalEngine:
    """Tests for StatisticalEngine."""

    def test_generate_numeric_statistics(self, sample_df):
        engine = StatisticalEngine()
        result = engine.generate(sample_df)

        assert "numeric_columns" in result
        assert "categorical_columns" in result
        assert "Salary" in result["numeric_columns"]
        assert "Age" in result["numeric_columns"]

        salary_stats = result["numeric_columns"]["Salary"]
        assert "mean" in salary_stats
        assert "median" in salary_stats
        assert "standard_deviation" in salary_stats
        assert salary_stats["mean"] > 0

    def test_generate_categorical_statistics(self, sample_df):
        engine = StatisticalEngine()
        result = engine.generate(sample_df)

        assert "Department" in result["categorical_columns"]
        dept_stats = result["categorical_columns"]["Department"]
        assert "unique_values" in dept_stats
        assert dept_stats["unique_values"] >= 1

    def test_generate_empty_dataframe(self, empty_df):
        engine = StatisticalEngine()
        result = engine.generate(empty_df)

        assert result["numeric_columns"] == {}
        assert result["categorical_columns"] == {}

    def test_statistics_are_real(self, numeric_only_df):
        engine = StatisticalEngine()
        result = engine.generate(numeric_only_df)

        a_stats = result["numeric_columns"]["A"]
        assert a_stats["mean"] == 3.0
        assert a_stats["minimum"] == 1.0
        assert a_stats["maximum"] == 5.0


class TestAnalyticsEngine:
    """Tests for AnalyticsEngine."""

    def test_analyze_produces_correlation_matrix(self, numeric_only_df):
        engine = AnalyticsEngine()
        result = engine.analyze(numeric_only_df)

        assert "correlation_matrix" in result
        assert "strongest_correlations" in result
        assert len(result["strongest_correlations"]) > 0

    def test_analyze_quality_metrics(self, sample_df):
        engine = AnalyticsEngine()
        result = engine.analyze(sample_df)

        assert "quality_metrics" in result
        quality = result["quality_metrics"]
        assert quality["rows"] == len(sample_df)
        assert quality["columns"] == len(sample_df.columns)

    def test_analyze_no_correlation_on_single_column(self):
        df = pd.DataFrame({"A": [1, 2, 3]})
        engine = AnalyticsEngine()
        result = engine.analyze(df)

        assert result["correlation_matrix"] == {}
        assert result["strongest_correlations"] == []

    def test_analyze_detects_missing_patterns(self):
        df = pd.DataFrame({
            "A": [1.0, None, 3.0],
            "B": [1.0, 2.0, 3.0],
        })
        engine = AnalyticsEngine()
        result = engine.analyze(df)

        assert "missing_patterns" in result
        assert result["missing_patterns"]["A"]["missing"] == 1


class TestDiscoveryEngine:
    """Tests for DiscoveryEngine."""

    def test_discover_numeric_columns(self, sample_df):
        engine = DiscoveryEngine()
        result = engine.discover(sample_df)

        assert "numeric_columns" in result
        assert len(result["numeric_columns"]) > 0

    def test_discover_categorical_columns(self, sample_df):
        engine = DiscoveryEngine()
        result = engine.discover(sample_df)

        assert "categorical_columns" in result
        assert len(result["categorical_columns"]) > 0

    def test_discover_target_candidates(self, sample_df):
        engine = DiscoveryEngine()
        result = engine.discover(sample_df)

        assert "target_candidates" in result
        assert "Salary" in result["target_candidates"]

    def test_discover_identifier_columns(self, sample_df):
        engine = DiscoveryEngine()
        result = engine.discover(sample_df)

        assert "identifier_columns" in result
        assert "EmployeeID" in result["identifier_columns"]

    def test_discover_empty_dataframe(self, empty_df):
        engine = DiscoveryEngine()
        result = engine.discover(empty_df)

        assert result["numeric_columns"] == []
        assert result["categorical_columns"] == []


class TestForecastingEngine:
    """Tests for ForecastingEngine."""

    def test_forecast_unavailable_without_datetime(self, sample_df):
        engine = ForecastingEngine()
        result = engine.forecast(sample_df)

        assert "available" in result
        assert result["available"] is False
        assert "reason" in result

    def test_forecast_available_with_datetime(self):
        df = pd.DataFrame({
            "date": pd.date_range("2023-01-01", periods=12, freq="ME"),
            "sales": [100 + i * 5 + (i % 3) * 10 for i in range(12)],
        })
        engine = ForecastingEngine()
        result = engine.forecast(df)

        assert result["available"] is True
        assert "forecast" in result
        assert len(result["forecast"]) == 12
        assert "method" in result
        assert result["method"] == "Exponential Smoothing"

    def test_forecast_refuses_insufficient_data(self):
        df = pd.DataFrame({
            "date": pd.date_range("2023-01-01", periods=5, freq="D"),
            "sales": [10, 20, 30, 40, 50],
        })
        engine = ForecastingEngine()
        result = engine.forecast(df)

        assert result["available"] is False
        assert "Not enough historical observations" in result["reason"]


class TestOptimizationEngine:
    """Tests for OptimizationEngine."""

    def test_optimize_does_not_solve_when_not_ready(self, sample_df):
        engine = OptimizationEngine()
        result = engine.optimize(sample_df)

        assert "readiness" in result
        assert "solution" in result
        if not result["readiness"]["ready"]:
            assert result["solution"]["success"] is False
            assert result["solution"]["status"] == "Not Ready"

    def test_optimize_produces_readiness_assessment(self, sample_df):
        engine = OptimizationEngine()
        result = engine.optimize(sample_df)

        assert "ready" in result["readiness"]
        assert "score" in result["readiness"]
        assert "summary" in result["readiness"]
        assert "reasons" in result["readiness"]

    def test_optimize_honest_about_limitations(self, sample_df):
        engine = OptimizationEngine()
        result = engine.optimize(sample_df)

        solution = result["solution"]
        if not solution["success"]:
            assert "message" in solution
            assert len(solution["message"]) > 0


class TestPredictiveEngine:
    """Tests for PredictiveEngine."""

    def test_predict_available_with_numeric_target(self, sample_df):
        engine = PredictiveEngine()
        result = engine.predict(sample_df)

        assert "available" in result
        if result["available"]:
            assert "target" in result
            assert "problem_type" in result
            assert "metrics" in result

    def test_predict_handles_empty_dataframe(self):
        engine = PredictiveEngine()
        result = engine.predict(pd.DataFrame())

        assert result["available"] is False
        assert "reason" in result or "metrics" in result

    def test_predict_does_not_fabricate_metrics(self, sample_df):
        engine = PredictiveEngine()
        result = engine.predict(sample_df)

        if result.get("available"):
            metrics = result.get("metrics", {})
            for metric_name, metric_value in metrics.items():
                if metric_name != "reason":
                    assert isinstance(metric_value, (int, float)), (
                        f"Metric {metric_name} should be numeric, got {type(metric_value)}"
                    )
