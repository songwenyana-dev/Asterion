# =============================================================================
# ARCHITECTURAL DECISION
#
# This file defines the statistical profile of a single dataset column.
#
# It is considered FROZEN.
#
# ColumnProfile is a pure value object. It carries data, not behavior.
# It does not compute statistics, validate datasets, infer types, or
# depend on any specific data source (pandas, SQL, Spark, etc.).
#
# New fields should only be added when a downstream strategy or engine
# has a demonstrated need for them—not because the statistic exists.
#
# Do not add median, std, variance, iqr, mode, entropy, skewness,
# kurtosis, quantiles, histogram bins, embeddings, or other derived
# statistics without architectural review.
#
# The dtype vocabulary should only be expanded when an engine or
# strategy has a demonstrated need for the new type. Do not add
# types speculatively.
# =============================================================================

"""
Column Profile — Statistical summary of a single dataset column.

This module defines ColumnProfile, a pure value object representing
the schema and statistical summary of one column in a dataset.

It is source-agnostic: it does not know about pandas, SQL, Spark,
or any other data engine. A separate profiling adapter produces
ColumnProfile instances from raw data sources.
"""

from dataclasses import dataclass
from typing import Any, ClassVar


# -- Platform-neutral logical type vocabulary ----------------------------

VALID_DTYPES: tuple[str, ...] = (
    "integer",
    "float",
    "string",
    "boolean",
    "datetime",
)
"""
Valid values for the `dtype` field.

These are logical types, not physical storage types. The profiling
adapter maps source-specific types into this vocabulary:

    pandas:  int64/Int64/UInt32      → "integer"
             float64/Float32         → "float"
             object (strings only)   → "string"
             bool/boolean            → "boolean"
             datetime64/datetime     → "datetime"

    SQL:     INTEGER/BIGINT/NUMBER   → "integer"
             FLOAT/DOUBLE/DECIMAL    → "float"
             VARCHAR/TEXT/CHAR       → "string"
             BOOLEAN                 → "boolean"
             TIMESTAMP/DATE/TIME     → "datetime"

This vocabulary is intentionally minimal. Types are added only when
a downstream engine or strategy has a demonstrated need for them.
Do not add types speculatively.
"""


@dataclass(frozen=True, slots=True)
class ColumnProfile:
    """
    Statistical summary of a single dataset column.

    Immutable. Pure data. No behavior, no computation, no type inference.

    All statistical fields (min, max, mean, etc.) are optional and
    default to None, meaning "not computed." A value of 0 is a
    legitimate statistic and is distinct from None.

    Sample values are representative examples only. They are not
    guaranteed to be unique, complete, or randomly selected. They
    exist to give discovery strategies a quick view of the data,
    not to serve as statistical truth.

    The `dtype` field uses platform-neutral logical type names from
    the module-level VALID_DTYPES vocabulary. The profiling adapter
    is responsible for mapping source-specific types into this
    normalized form.
    """

    VALID_DTYPES: ClassVar[tuple[str, ...]] = VALID_DTYPES
    """Convenience accessor for the module-level VALID_DTYPES constant.

    Strategies and adapters can reference either ColumnProfile.VALID_DTYPES
    or the module-level VALID_DTYPES. They are the same object.
    """

    # -- Fields ----------------------------------------------------------

    name: str
    """Column name as it appears in the source dataset.

    This is the raw name, not normalized. Normalization is the
    responsibility of discovery strategies and lookup engines.
    """

    dtype: str
    """Logical data type from the platform-neutral vocabulary.

    Must be one of VALID_DTYPES. Examples:

        "integer"
        "float"
        "string"
        "boolean"
        "datetime"

    The profiling adapter is responsible for translating source-specific
    type systems into this normalized form. Discovery strategies and
    engines should never need to handle pandas-specific or SQL-specific
    type names.
    """

    sample_values: tuple[Any, ...] = ()
    """Representative example values from this column.

    Invariant: these are examples only. They are not guaranteed to
    be unique, complete, randomly selected, or statistically
    representative. Strategies must not treat them as population
    data. An empty tuple means no samples were collected.

    Must not be None. Use an empty tuple to represent absence.
    """

    null_count: int = 0
    """Number of null/missing values in this column. Non-negative."""

    unique_count: int = 0
    """Number of distinct values in this column. Non-negative.

    A value of 0 with null_count == 0 means uniqueness was not
    computed (or the column is empty). Strategies should treat
    unique_count as a hint, not a precise cardinality guarantee.
    """

    is_nullable: bool = False
    """Whether the column schema permits null values.

    This is a schema-level property, not derived from null_count.
    A column may be nullable (is_nullable=True) even if null_count
    is 0, because no nulls appear in the current sample. Conversely,
    a column may have null_count > 0 even if the schema says
    is_nullable=False, indicating a data quality issue.
    """

    min: float | None = None
    """Minimum value, if the column is numeric and min was computed.

    None means not applicable (non-numeric) or not computed.
    """

    max: float | None = None
    """Maximum value, if the column is numeric and max was computed.

    None means not applicable (non-numeric) or not computed.
    """

    mean: float | None = None
    """Arithmetic mean, if the column is numeric and mean was computed.

    None means not applicable (non-numeric) or not computed.
    """

    def __post_init__(self) -> None:
        """Validate invariants on construction."""
        if not self.name or not self.name.strip():
            raise ValueError("Column name is required and cannot be empty")

        if not self.dtype or not self.dtype.strip():
            raise ValueError("Column dtype is required and cannot be empty")

        if self.dtype not in VALID_DTYPES:
            raise ValueError(
                f"Invalid dtype '{self.dtype}'. "
                f"Must be one of: {', '.join(VALID_DTYPES)}"
            )

        if self.sample_values is None:
            raise ValueError(
                "sample_values cannot be None. Use an empty tuple to "
                "represent no samples."
            )

        if self.null_count < 0:
            raise ValueError(
                f"null_count must be non-negative. Got {self.null_count}"
            )

        if self.unique_count < 0:
            raise ValueError(
                f"unique_count must be non-negative. Got {self.unique_count}"
            )