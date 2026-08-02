"""
Candidate Resolver — Deduplication policy for discovery candidates.

This module defines CandidateResolver, the policy component that
resolves duplicate candidates produced by multiple discovery
strategies. It is injected into BusinessConceptDiscovery so that
the deduplication policy can evolve independently of the
orchestration pipeline.

The default policy is simple: for each (column_name, concept_id)
pair, keep the candidate with the highest confidence. If
confidences are equal, the first candidate encountered wins.

Future policies may combine evidence, flag disagreements for human
review, prefer deterministic strategies over probabilistic ones,
or apply strategy-specific weights. All such changes are isolated
to this class.

FROZEN. This is a policy component. The default behavior is stable.
New resolution strategies should be implemented as new classes
satisfying the same interface, not by modifying this one.
"""

from .concept_candidate import ConceptCandidate


class CandidateResolver:
    """
    Resolves duplicate discovery candidates.

    When multiple strategies propose candidates for the same
    column-to-concept pair, the resolver decides which candidate
    to keep. This is business policy, not orchestration. It is
    extracted into its own class so the orchestrator remains
    closed for modification when resolution rules change.

    The default policy:
        - Group candidates by (column_name, concept_id).
        - Keep the candidate with the highest confidence.
        - On equal confidence, keep the first encountered.
        - Preserve insertion order of first occurrence.
    """

    def resolve(
        self,
        candidates: tuple[ConceptCandidate, ...],
    ) -> tuple[ConceptCandidate, ...]:
        """Resolve duplicate candidates.

        Deduplicates by (column_name, concept_id), keeping the
        candidate with the highest confidence for each pair.
        Insertion order of first occurrence is preserved.

        Relies on Python 3.7+ dict insertion order: updating an
        existing key does not change its position. Do not replace
        the internal dict with a data structure that lacks
        ordered-insertion semantics.

        Args:
            candidates: Raw candidates from all strategies. May
                        contain duplicates.

        Returns:
            Deduplicated candidates in the order they were first
            encountered.
        """
        best: dict[tuple[str, str], ConceptCandidate] = {}

        for candidate in candidates:
            key = (candidate.column_name, candidate.concept_id)
            existing = best.get(key)

            if existing is None or candidate.confidence > existing.confidence:
                best[key] = candidate

        return tuple(best.values())