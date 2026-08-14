"""
Tests for ExecutionContext.
"""

import time

import pytest

from app.intelligence.execution_context import ExecutionContext, PipelineTimer


class TestExecutionContext:
    """Tests for ExecutionContext."""

    def test_create_context(self):
        context = ExecutionContext(
            dataset_id="test-123",
            filename="test.csv",
        )
        assert context.dataset_id == "test-123"
        assert context.filename == "test.csv"
        assert context.success is True
        assert context.error is None
        assert context.duration_ms == 0.0

    def test_with_stage(self):
        context = ExecutionContext(
            dataset_id="test-123",
            filename="test.csv",
        )
        updated = context.with_stage("profiling", {"rows": 100})
        assert "profiling" in updated.stages
        assert updated.stages["profiling"]["success"] is True
        assert updated.stages["profiling"]["result"]["rows"] == 100

    def test_with_error(self):
        context = ExecutionContext(
            dataset_id="test-123",
            filename="test.csv",
        )
        updated = context.with_error("Something went wrong")
        assert updated.success is False
        assert updated.error == "Something went wrong"

    def test_to_dict(self):
        context = ExecutionContext(
            dataset_id="test-123",
            filename="test.csv",
            duration_ms=150.5,
        )
        context = context.with_stage("test", {"value": 42})
        d = context.to_dict()
        assert d["dataset_id"] == "test-123"
        assert d["filename"] == "test.csv"
        assert d["duration_ms"] == 150.5
        assert "test" in d["stages"]

    def test_safe_serialize_limits_size(self):
        context = ExecutionContext(
            dataset_id="test-123",
            filename="test.csv",
        )
        large_list = list(range(1000))
        result = context._safe_serialize(large_list)
        assert len(result) == 10

    def test_safe_serialize_excludes_callables(self):
        context = ExecutionContext(
            dataset_id="test-123",
            filename="test.csv",
        )
        obj = {"key": lambda x: x}
        result = context._safe_serialize(obj)
        assert "key" not in result

    def test_pipeline_timer_success(self):
        context = ExecutionContext(
            dataset_id="test-123",
            filename="test.csv",
        )
        timer = PipelineTimer(context, "test_stage")
        with timer:
            time.sleep(0.01)
        context = timer.context
        assert "test_stage" in context.stages
        assert context.stages["test_stage"]["success"] is True

    def test_pipeline_timer_failure(self):
        context = ExecutionContext(
            dataset_id="test-123",
            filename="test.csv",
        )
        timer = PipelineTimer(context, "test_stage")
        try:
            with timer:
                raise ValueError("Test error")
        except ValueError:
            pass
        context = timer.context
        assert "error" in context.stages
        assert context.stages["error"]["success"] is False
        assert "Test error" in context.stages["error"]["result"]
