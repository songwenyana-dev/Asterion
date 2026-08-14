"""
Tests for the Semantic Resolver.

Verifies that the knowledge layer correctly resolves column names
to business concepts.
"""

import pandas as pd
import pytest

from app.intelligence.semantic_resolver import SemanticResolver


@pytest.fixture
def resolver():
    return SemanticResolver()


@pytest.fixture
def hr_df():
    return pd.DataFrame({
        "EmployeeID": [1, 2, 3],
        "Name": ["Alice", "Bob", "Charlie"],
        "Department": ["HR", "Engineering", "Sales"],
        "Salary": [60000, 80000, 75000],
        "Age": [28, 35, 42],
    })


@pytest.fixture
def finance_df():
    return pd.DataFrame({
        "Revenue": [100000, 200000, 150000],
        "Cost": [50000, 100000, 75000],
        "Profit": [50000, 100000, 75000],
    })


@pytest.fixture
def empty_df():
    return pd.DataFrame()


class TestSemanticResolver:
    """Tests for SemanticResolver."""

    def test_resolve_hr_columns(self, resolver, hr_df):
        results = resolver.resolve_dataframe(hr_df)

        assert results["EmployeeID"] is not None
        assert results["EmployeeID"]["concept_name"] == "Employee ID"
        assert results["EmployeeID"]["semantic_type"] == "entity"

        assert results["Name"] is not None
        assert results["Name"]["concept_name"] == "Employee Name"

        assert results["Department"] is not None
        assert results["Department"]["concept_name"] == "Department"

        assert results["Salary"] is not None
        assert results["Salary"]["concept_name"] == "Salary"
        assert results["Salary"]["semantic_type"] == "metric"

        assert results["Age"] is not None
        assert results["Age"]["concept_name"] == "Age"

    def test_resolve_finance_columns(self, resolver, finance_df):
        results = resolver.resolve_dataframe(finance_df)

        assert results["Revenue"] is not None
        assert results["Revenue"]["concept_name"] == "Revenue"

        assert results["Cost"] is not None
        assert results["Cost"]["concept_name"] == "Cost"

        assert results["Profit"] is not None
        assert results["Profit"]["concept_name"] == "Profit"

    def test_resolve_unknown_column(self, resolver, hr_df):
        results = resolver.resolve_column("UnknownColumn")
        assert results is None

    def test_resolve_empty_dataframe(self, resolver, empty_df):
        results = resolver.resolve_dataframe(empty_df)
        assert results == {}

    def test_resolve_single_column(self, resolver):
        results = resolver.resolve_column("salary")
        assert results is not None
        assert results["concept_name"] == "Salary"

    def test_resolve_empty_string(self, resolver):
        results = resolver.resolve_column("")
        assert results is None

    def test_resolve_case_insensitive(self, resolver):
        results_lower = resolver.resolve_column("salary")
        results_upper = resolver.resolve_column("SALARY")
        results_mixed = resolver.resolve_column("Salary")

        assert results_lower is not None
        assert results_upper is not None
        assert results_mixed is not None
        assert results_lower["concept_id"] == results_upper["concept_id"]
        assert results_lower["concept_id"] == results_mixed["concept_id"]

    def test_resolve_returns_aliases(self, resolver):
        results = resolver.resolve_column("salary")
        assert results is not None
        assert "aliases" in results
        assert len(results["aliases"]) > 0
