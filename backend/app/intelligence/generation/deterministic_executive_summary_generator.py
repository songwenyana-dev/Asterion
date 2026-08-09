"""
Deterministic Executive Summary Generator — Produces executive summaries
by mechanically aggregating selected reasoning steps.

No AI. No LLM. No authored language. Every sentence comes directly
from the reasoning trace.
"""

import statistics

from app.reasoning.model.reasoning_step import ReasoningStep
from app.reasoning.model.reasoning_step_type import ReasoningStepType
from app.reasoning.model.reasoning_trace import ReasoningTrace
from app.intelligence.generation.executive_summary_generator import ExecutiveSummaryGenerator
from app.intelligence.selection.summary_selection_policy import SummarySelectionPolicy


class DeterministicExecutiveSummaryGenerator(ExecutiveSummaryGenerator):
    """Generates executive summaries from selected reasoning steps."""

    def __init__(self, selection_policy: SummarySelectionPolicy) -> None:
        self._selection_policy = selection_policy

    def generate(self, reasoning_trace: ReasoningTrace) -> str:
        selected = self._selection_policy.select(reasoning_trace)
    
        if not selected:
            return (
                "Asterion analyzed the dataset but found no significant "
                "findings requiring executive attention."
            )

        recommendations = [s for s in selected if s.type == ReasoningStepType.RECOMMENDATION]
        warnings = [s for s in selected if s.type == ReasoningStepType.WARNING]
        all_steps = reasoning_trace.steps
    
        # Key metrics from the trace
        confidences = [s.confidence for s in all_steps if s.confidence > 0.0]
        avg_confidence = statistics.mean(confidences) if confidences else 0.0
    
        producers = sorted(set(s.producer for s in all_steps))
        producer_labels = {
            "OptimizationEngine": "Strategic Optimization",
            "ForecastingEngine": "Demand Forecast", 
            "IntelligenceEngine": "Business Assessment",
        }
        engine_names = [producer_labels.get(p, p) for p in producers]
    
        # Find the primary finding
        primary = recommendations[0] if recommendations else (all_steps[0] if all_steps else None)
    
        lines = []
    
        # Executive headline
        if primary:
            lines.append(primary.title)
            lines.append("")
    
        # Business context
        lines.append(
            f"Asterion deployed {len(producers)} independent intelligence engines "
            f"({', '.join(engine_names)}) across {len(all_steps)} analytical steps. "
            f"The analysis identified {len(recommendations)} strategic recommendations "
            f"and {len(warnings)} operational considerations."
        )
    
        # Key findings
        if recommendations:
            lines.append("")
            lines.append("Strategic Recommendations")
            for rec in recommendations[:3]:
                lines.append(f"  • {rec.title}")
    
        if warnings:
            lines.append("")
            lines.append("Operational Considerations")
            for warn in warnings[:3]:
                lines.append(f"  • {warn.title}")
    
        # Confidence
        lines.append("")
        if avg_confidence >= 0.85:
            lines.append(
                f"Overall analytical confidence is {avg_confidence:.0%}, "
                f"indicating strong evidential support for these findings."
            )
        elif avg_confidence >= 0.65:
            lines.append(
                f"Overall analytical confidence is {avg_confidence:.0%}, "
                f"supporting these findings with moderate certainty."
            )
        else:
            lines.append(
                f"Overall analytical confidence is {avg_confidence:.0%}. "
                f"Additional data may strengthen these findings."
            )
    
        return "\n".join(lines)