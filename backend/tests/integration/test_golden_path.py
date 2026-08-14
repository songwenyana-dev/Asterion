"""
Golden-path integration test for Asterion.

This test verifies the complete analysis pipeline end-to-end:
upload → profiling → analysis → intelligence → evidence → reasoning
→ recommendation → dashboard.

It uses the sample employees.csv dataset as a test fixture, not as
a hardcoded special case.
"""

import io
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database.database import engine, Base
from app.models.dataset import Dataset


@pytest.fixture(scope="module")
def client():
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def sample_csv():
    df = pd.read_csv("sample_data/employees.csv")
    buffer = io.BytesIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)
    return buffer


class TestGoldenPath:
    """End-to-end integration tests for the Asterion pipeline."""

    def test_upload_returns_dashboard(self, client, sample_csv):
        response = client.post(
            "/upload/",
            files={"file": ("employees.csv", sample_csv, "text/csv")},
        )
        assert response.status_code == 200
        data = response.json()

        assert "dashboard" in data
        dashboard = data["dashboard"]

        assert "dataset" in dashboard
        assert "overview" in dashboard
        assert "statistics" in dashboard
        assert "analytics" in dashboard
        assert "predictive" in dashboard
        assert "forecasting" in dashboard
        assert "optimization" in dashboard
        assert "executive_summary" in dashboard
        assert "discoveries" in dashboard
        assert "insights" in dashboard
        assert "recommendations" in dashboard
        assert "visualizations" in dashboard
        assert "report" in dashboard
        assert "reasoning_chains" in dashboard
        assert "evidence_registry" in dashboard

    def test_upload_produces_evidence_backed_outputs(self, client, sample_csv):
        response = client.post(
            "/upload/",
            files={"file": ("employees.csv", sample_csv, "text/csv")},
        )
        assert response.status_code == 200
        data = response.json()
        dashboard = data["dashboard"]

        reasoning_chains = dashboard.get("reasoning_chains", [])
        assert len(reasoning_chains) > 0, "Should produce reasoning chains"

        for chain in reasoning_chains:
            assert "observation" in chain
            assert "evidence" in chain
            assert len(chain["evidence"]) > 0, "Every chain must have evidence"
            assert "interpretation" in chain
            assert "implication" in chain
            assert "recommendation" in chain
            assert "confidence" in chain
            assert 0.0 <= chain["confidence"] <= 1.0

        evidence_registry = dashboard.get("evidence_registry", [])
        assert len(evidence_registry) > 0, "Should produce evidence"

        for evidence in evidence_registry:
            assert "evidence_type" in evidence
            assert "description" in evidence
            assert "source" in evidence
            assert "confidence" in evidence
            assert 0.0 <= evidence["confidence"] <= 1.0

    def test_optimization_does_not_produce_fake_results(self, client, sample_csv):
        response = client.post(
            "/upload/",
            files={"file": ("employees.csv", sample_csv, "text/csv")},
        )
        assert response.status_code == 200
        data = response.json()
        dashboard = data["dashboard"]

        optimization = dashboard["optimization"]
        readiness = optimization["readiness"]
        solution = optimization["solution"]

        if not readiness["ready"]:
            assert solution["success"] is False, (
                "Solver must not produce results when readiness is False"
            )
            assert solution["status"] == "Not Ready"

    def test_forecasting_unavailable_without_datetime(self, client, sample_csv):
        response = client.post(
            "/upload/",
            files={"file": ("employees.csv", sample_csv, "text/csv")},
        )
        assert response.status_code == 200
        data = response.json()
        dashboard = data["dashboard"]

        assert dashboard["forecasting"]["available"] is False
        assert "reason" in dashboard["forecasting"]

    def test_executive_summary_contains_key_findings(self, client, sample_csv):
        response = client.post(
            "/upload/",
            files={"file": ("employees.csv", sample_csv, "text/csv")},
        )
        assert response.status_code == 200
        data = response.json()
        dashboard = data["dashboard"]

        summary = dashboard["executive_summary"]
        assert "key_findings" in summary
        assert "capabilities_available" in summary
        assert "reasoning_count" in summary
        assert summary["reasoning_count"] > 0

    def test_insights_are_present(self, client, sample_csv):
        response = client.post(
            "/upload/",
            files={"file": ("employees.csv", sample_csv, "text/csv")},
        )
        assert response.status_code == 200
        data = response.json()
        dashboard = data["dashboard"]

        insights = dashboard["insights"]["insights"]
        assert len(insights) > 0

    def test_datasets_list_endpoint(self, client, sample_csv):
        client.post(
            "/upload/",
            files={"file": ("employees.csv", sample_csv, "text/csv")},
        )
        response = client.get("/datasets/")
        assert response.status_code == 200
        datasets = response.json()
        assert len(datasets) > 0

    def test_question_answering_endpoint(self, client, sample_csv):
        upload_response = client.post(
            "/upload/",
            files={"file": ("employees.csv", sample_csv, "text/csv")},
        )
        assert upload_response.status_code == 200
        dataset_id = upload_response.json()["dashboard"]["dataset"]["dataset_id"]

        question_response = client.post(
            "/questions/",
            data={"dataset_filename": f"{dataset_id}.csv", "question": "Tell me about the data"},
        )
        assert question_response.status_code == 200
        result = question_response.json()
        assert "answer" in result
        assert "evidence" in result
        assert "confidence" in result
        assert "limitations" in result

    def test_empty_dataset_handled_gracefully(self, client):
        empty_df = pd.DataFrame()
        buffer = io.BytesIO()
        empty_df.to_csv(buffer, index=False)
        buffer.seek(0)

        response = client.post(
            "/upload/",
            files={"file": ("empty.csv", buffer, "text/csv")},
        )
        assert response.status_code == 200
