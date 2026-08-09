"""
Executive Summary Generator — Protocol for synthesizing a ReasoningTrace
into an executive narrative.

This module defines ExecutiveSummaryGenerator, the Protocol that every
summary generator must satisfy.

A generator performs semantic compression: it transforms a complete
ReasoningTrace into a concise summary by selecting and preserving
the most significant claims. It does not author new content, invent
narrative glue, or make editorial decisions.

Design invariants:
    - Every sentence in the output must correspond to one or more
      ReasoningSteps in the trace.
    - No ReasoningStep may be materially misrepresented.
    - The generator compresses; it never concludes.
    - Compression, omission, and reordering are allowed.
      Fabrication and misrepresentation are not.
    - The generator selects *what* to communicate, not *how* to
      phrase it for a specific audience. Wording, formatting,
      bullets, and localization belong to Presentation.
"""

from typing import Protocol, runtime_checkable

from app.reasoning.model.reasoning_trace import ReasoningTrace


@runtime_checkable
class ExecutiveSummaryGenerator(Protocol):
    """Synthesizes a ReasoningTrace into an executive summary.

    A generator selects and preserves the most significant claims
    from a reasoning trace. It does not author new content, add
    narrative glue, or decide how the summary will be displayed.
    """

    def generate(self, reasoning_trace: ReasoningTrace) -> str:
        """Synthesize the reasoning trace into a summary.

        Args:
            reasoning_trace: The complete reasoning chain to synthesize.

        Returns:
            A summary composed of claims from the trace. Each sentence
            originates from one or more ReasoningSteps. The returned
            string is an implementation choice; future implementations
            may return a structured value object.
        """
        ...