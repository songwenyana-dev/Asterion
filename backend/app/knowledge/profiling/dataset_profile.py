# =============================================================================
# ARCHITECTURAL DECISION
#
# This file defines the statistical profile of a single dataset.
#
# It is considered FROZEN.
#
# DatasetProfile is a pure value object. It carries data, not behavior.
# It does not compute statistics, validate raw datasets, infer types,
# or depend on any specific data source (pandas, SQL, Spark, etc.).
#
# It is an aggregate of ColumnProfile instances. It enforces only
# its own structural invariants: name, columns, row count, and
# column name uniqueness.
#
# Do not add dataset-level statistics, schema inference logic,
# join detection, foreign key discovery, or lineage tracking
# without architectural review.
# =============================================================================

"""
Dataset Profile — Statistical summary of a single dataset.

This module defines DatasetProfile, a pure value object representing
the schema and statistical summary of one dataset.

It is source-agnostic: it does not know about pandas DataFrames,
SQL tables, Spark DataFrames, or any other data engine. A separate
profiling adapter produces DatasetProfile instances from raw data
sources by aggregating ColumnProfile instances.
"""

from dataclasses import dataclass

from .column_profile import ColumnProfile


@dataclass(frozen=True, slots=True)
class DatasetProfile:
    """
    Statistical summary of a single dataset.

    Immutable. Pure data. No behavior, no computation, no inference.

    A DatasetProfile is an aggregate of ColumnProfile instances,
    each describing one column in the dataset. It carries only
    dataset-level metadata: name, columns, and row count.

    Column ordering is preserved: `columns` is a tuple, not a set.
    The order matches the column order in the source dataset, which
    may be meaningful for certain strategies (e.g., time-series
    column adjacency).

    Column name uniqueness is case-sensitive: "Revenue" and "revenue"
    are distinct columns. Normalization and case-insensitive matching
    belong to the discovery layer, not the profiling layer. The
    profile reflects the physical schema as reported by the source.
    """

    name: str
    """Dataset name as it appears in the source system.

    This is the raw name, not normalized. It may be a file name
    (e.g., "sales_q3_2024.csv"), a table name (e.g.,
    "finance.employee_costs"), or any other source identifier.

    Normalization and concept resolution are the responsibility
    of discovery strategies, not the profile.
    """

    columns: tuple[ColumnProfile, ...]
    """Column profiles in source column order.

    Must not be empty. A dataset with no columns is invalid for
    profiling purposes. Column names must be unique within the
    dataset. Uniqueness is case-sensitive: "Revenue" and "revenue"
    are distinct columns.

    Each ColumnProfile is itself an immutable value object with
    its own invariants already validated.
    """

    row_count: int = 0
    """Number of rows in the dataset. Non-negative.

    A value of 0 means the dataset is empty (schema but no data).
    This is distinct from a dataset that has not been profiled.
    """

    def __post_init__(self) -> None:
        """Validate dataset-level invariants on construction."""
        if not self.name or not self.name.strip():
            raise ValueError("Dataset name is required and cannot be empty")

        if not self.columns:
            raise ValueError(
                "Dataset must have at least one column. "
                "An empty dataset cannot be profiled."
            )

        if self.row_count < 0:
            raise ValueError(
                f"row_count must be non-negative. Got {self.row_count}"
            )

        # Column name uniqueness is case-sensitive by design.
        # Normalization belongs to discovery, not profiling.
        seen: set[str] = set()
        for col in self.columns:
            if col.name in seen:
                raise ValueError(
                    f"Duplicate column name in dataset '{self.name}': "
                    f"'{col.name}' appears more than once."
                )
            seen.add(col.name)