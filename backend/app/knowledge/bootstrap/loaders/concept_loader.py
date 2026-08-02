"""
Concept Loader — Protocol for loading BusinessConcepts into the system.

This module defines ConceptLoader, the Protocol that every concept
loader must satisfy.

A loader is a pure producer: given nothing, it returns BusinessConcepts.
It does not register them, validate them, or know about any registry.
Registration is the bootstrapper's responsibility.

This keeps loaders independent of storage, easily testable, and
composable. A JSON loader, database loader, or API loader all
satisfy the same contract.

Architectural invariants:
    - Loaders are side-effect-free.
    - Loaders should produce deterministic output for the same source.
    - Loaders never register concepts.

FROZEN. Do not add save, reload, validate, initialize, close, or
register to this protocol.
"""

from typing import Protocol, runtime_checkable

from ...model.business_concept import BusinessConcept


@runtime_checkable
class ConceptLoader(Protocol):
    """
    Protocol for loading BusinessConcepts.

    A ConceptLoader produces BusinessConcept instances from some
    source: a static Python catalog, a JSON file, a database, an
    external API, etc.

    It is a pure producer. It does not register concepts, mutate
    a store, or perform validation beyond what BusinessConcept
    enforces on construction. Registration is the bootstrapper's
    responsibility.

    Single method: load() → tuple[BusinessConcept, ...]
    """

    def load(self) -> tuple[BusinessConcept, ...]:
        """Load BusinessConcepts from the source.

        Returns:
            A tuple of BusinessConcept instances.
            May be empty if the source contains no concepts.
            Must not return None.
            Every element must be a BusinessConcept instance.
        """
        ...