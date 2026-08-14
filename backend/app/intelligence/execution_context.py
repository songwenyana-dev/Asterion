"""
Execution Context — Captures metadata about an analysis execution.

Every call to AsterionOrchestrator.process() produces an ExecutionContext
that answers:

- When was this analysis run?
- Which dataset was analyzed?
- How long did it take?
- Did it succeed?
- What errors occurred?

This is the foundation for:
- data lineage
- audit trails
- reproducibility
- observability
- debugging
- caching
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class ExecutionContext:
    """
    Immutable record of an analysis execution.
    """

    dataset_id: str
    filename: str
    started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    duration_ms: float = 0.0
    success: bool = True
    error: str | None = None
    stages: dict[str, Any] = field(default_factory=dict)

    def with_stage(self, name: str, result: Any) -> ExecutionContext:
        """
        Record a pipeline stage result.

        Returns a new ExecutionContext with the stage recorded.
        """
        stages = dict(self.stages)
        stages[name] = {
            "success": True,
            "result": self._safe_serialize(result),
        }
        return ExecutionContext(
            dataset_id=self.dataset_id,
            filename=self.filename,
            started_at=self.started_at,
            duration_ms=self.duration_ms,
            success=self.success,
            error=self.error,
            stages=stages,
        )

    def with_error(self, error: str) -> ExecutionContext:
        """
        Record a pipeline error.

        Returns a new ExecutionContext with the error recorded.
        """
        stages = dict(self.stages)
        stages["error"] = {
            "success": False,
            "result": error,
        }
        return ExecutionContext(
            dataset_id=self.dataset_id,
            filename=self.filename,
            started_at=self.started_at,
            duration_ms=self.duration_ms,
            success=False,
            error=error,
            stages=stages,
        )

    def to_dict(self) -> dict[str, Any]:
        """
        Serialize to a dictionary for API responses.
        """
        return {
            "dataset_id": self.dataset_id,
            "filename": self.filename,
            "started_at": self.started_at.isoformat(),
            "duration_ms": round(self.duration_ms, 2),
            "success": self.success,
            "error": self.error,
            "stages": {
                name: stage_data
                for name, stage_data in self.stages.items()
            },
        }

    @staticmethod
    def _safe_serialize(obj: Any) -> Any:
        """
        Safely serialize an object for storage in the context.

        Avoids storing large or non-serializable objects.
        """
        if isinstance(obj, dict):
            return {
                k: ExecutionContext._safe_serialize(v)
                for k, v in obj.items()
                if not callable(v)
            }
        if isinstance(obj, (str, int, float, bool, type(None))):
            return obj
        if isinstance(obj, (list, tuple)):
            return [ExecutionContext._safe_serialize(item) for item in obj[:10]]
        return str(type(obj).__name__)


class PipelineTimer:
    """
    Context manager for timing pipeline stages.
    """

    def __init__(self, context: ExecutionContext, stage_name: str):
        self.context = context
        self.stage_name = stage_name
        self.start_time: float = 0.0

    def __enter__(self):
        self.start_time = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = (time.perf_counter() - self.start_time) * 1000
        if exc_type is not None:
            self.context = self.context.with_error(
                f"{self.stage_name}: {exc_val}"
            )
        else:
            self.context = self.context.with_stage(
                self.stage_name, {"duration_ms": duration}
            )
        return False
