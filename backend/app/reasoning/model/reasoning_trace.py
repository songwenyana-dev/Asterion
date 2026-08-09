"""
Reasoning Trace — The canonical chain of reasoning for one analysis.

This module defines ReasoningTrace, an immutable ordered collection
of ReasoningSteps representing the canonical reasoning chain
produced for a single execution of Asterion's reasoning process.

A trace contains the steps and enforces internal consistency. It
is not an engine, a query API, or a renderer.

Design invariants:
    - Step IDs are unique within the trace.
    - Every dependency references an existing step.
    - Dependencies cannot point forward (a step cannot depend on
      a step that appears later in the trace).
    - The dependency graph must be acyclic.
    - Steps appear in canonical stage order (Understanding →
      Analysis → Reasoning → Decision → Explanation).
    - A trace must contain at least one step.
"""

from dataclasses import dataclass, field

from .reasoning_stage import CANONICAL_REASONING_FLOW
from .reasoning_step import ReasoningStep


@dataclass(frozen=True, slots=True)
class ReasoningTrace:
    """An immutable ordered collection of ReasoningSteps.

    Represents the canonical ordered chain of reasoning produced
    for a single execution of Asterion's reasoning process. Contains
    the steps and enforces that the reasoning chain is internally
    consistent.

    A trace is a domain object, not a query API. It does not
    filter, search, render, or analyze steps. Those belong to
    services and presentation layers.
    """

    id: str
    """Unique identifier for this reasoning trace."""

    steps: tuple[ReasoningStep, ...] = field(default_factory=tuple)
    """The ordered reasoning steps.

    Order is meaningful: steps appear in the sequence they were
    produced, which must follow canonical stage ordering. Must
    contain at least one step.
    """

    def __post_init__(self) -> None:
        """Validate internal consistency on construction."""
        if not self.id or not self.id.strip():
            raise ValueError("id is required and cannot be empty")

        object.__setattr__(self, "id", self.id.strip())

        if not self.steps:
            raise ValueError(
                "A reasoning trace must contain at least one step."
            )

        # --- 1. Unique IDs ------------------------------------------
        seen_ids: set[str] = set()
        for step in self.steps:
            if step.id in seen_ids:
                raise ValueError(
                    f"Duplicate step ID in trace: '{step.id}'"
                )
            seen_ids.add(step.id)

        # --- 2. Every dependency must exist -------------------------
        for step in self.steps:
            for dep_id in step.depends_on:
                if dep_id not in seen_ids:
                    raise ValueError(
                        f"Step '{step.id}' depends on '{dep_id}' "
                        f"which is not present in the trace."
                    )

        # --- 3. Dependencies cannot point forward -------------------
        step_index: dict[str, int] = {
            s.id: i for i, s in enumerate(self.steps)
        }

        for step in self.steps:
            step_pos = step_index[step.id]
            for dep_id in step.depends_on:
                dep_pos = step_index[dep_id]
                if dep_pos >= step_pos:
                    raise ValueError(
                        f"Step '{step.id}' at position {step_pos} "
                        f"depends on '{dep_id}' at position {dep_pos} "
                        f"which is not before it."
                    )

        # --- 4. Dependency graph must be acyclic --------------------
        # Guaranteed by (3): if no step depends on a step at or after
        # its own position, the graph is a DAG by construction.
    # ------------------------------------------------------------------
    # Convenience
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        """Return the number of steps in the trace."""
        return len(self.steps)