"""
Metadata vocabulary for the Knowledge Layer.

This package defines the canonical metadata types used by
BusinessConcept metadata.

Modules:
    - Aggregation
    - ConceptKind
    - Domain
    - Measurement
    - MetadataKeys
    - TemporalType

Import from this package instead of individual modules wherever
possible.

FROZEN.
"""

from .aggregation import Aggregation
from .concept_kind import ConceptKind
from .domain import Domain
from .measurement import Measurement
from .metadata_keys import MetadataKeys
from .temporal_type import TemporalType

__all__ = (
    "Aggregation",
    "ConceptKind",
    "Domain",
    "Measurement",
    "MetadataKeys",
    "TemporalType",
)