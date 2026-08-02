from __future__ import annotations

import pandas as pd


class ConstraintMatrixBuilder:
    """
    Assembles the solver-ready constraint matrix from detected
    constraints, selected decision variables, and an (optional)
    coefficient estimation from ConstraintCoefficientEstimator.

    Mirrors ObjectiveFunctionBuilder's contract exactly:

        - The Estimator (ConstraintCoefficientEstimator) owns real
          evidence, scores, rankings, confidence, and explainability
          derived from data.
        - The Builder (this class) owns assembly, ordering,
          validation, and fallback behavior when no estimator output
          is available. It never estimates coefficients from data,
          and never depends on ConstraintCoefficientEstimator
          existing -- it can be built, tested, and used with
          coefficient_estimation=None entirely on its own.

    Unlike ObjectiveFunctionBuilder's fallback (uniform equal
    weighting, which keeps every variable in the objective), this
    builder's fallback for an unusable constraint is to EXCLUDE that
    constraint from the solver-ready matrix entirely, rather than
    silently apply a uniform coefficient across every variable. A
    constraint with no structural evidence contributes a
    mathematically meaningless row (e.g. "sum of all variables <=
    bound") that corrupts the optimization rather than constraining
    it -- that fabricated aggregate constraint was the original bug.
    Excluding it and reporting the exclusion is more honest than
    guessing, and is symmetric with ObjectiveDetector's own fix:
    Asterion should say "I can't model this" rather than pretend it
    did.
    """

    FALLBACK_METHOD = (
        "Fallback: no coefficient estimation was supplied. All "
        "detected constraints were excluded from the solver-ready "
        "matrix rather than assigned a uniform, structurally "
        "unjustified coefficient."
    )

    def build(
        self,
        constraints: dict,
        variables: dict,
        coefficient_estimation: dict | None = None,
    ) -> dict:
        """
        Args:
            constraints: Output of ConstraintDetector.detect().
            variables: Output of DecisionVariableDiscovery.discover().
            coefficient_estimation: Output of
                ConstraintCoefficientEstimator.estimate(), or None.

        Returns:
            {
                "variable_names": list[str],
                "active_constraints": [
                    {"name", "type", "relation", "bound", "coefficients": [...]},
                    ...
                ],
                "excluded_constraints": [
                    {"name", "reason"},
                    ...
                ],
                "constraint_matrix": list[list[float]],
                "constraint_bounds": list[float],
                "coefficient_estimation": dict,  # always present, never None
            }
        """

        variable_names = [
            variable["name"]
            for variable in variables.get("variables", [])
        ]

        resolved_estimation = self._resolve_estimation(coefficient_estimation)

        estimated_coefficients = resolved_estimation["coefficients"]

        active_constraints = []

        excluded_constraints = []

        constraint_matrix = []

        constraint_bounds = []

        for constraint in constraints.get("constraints", []):

            name = constraint["name"]

            row = estimated_coefficients.get(name)

            if not row:

                excluded_constraints.append(
                    {
                        "name": name,
                        "reason": (
                            "No usable coefficient estimation available "
                            "for this constraint; excluded from the "
                            "solver-ready matrix."
                        ),
                    }
                )

                continue

            missing = [
                variable_name
                for variable_name in variable_names
                if variable_name not in row
            ]

            if missing:

                raise ValueError(
                    f"Coefficient estimation for constraint '{name}' is "
                    f"missing entries for decision variables {missing}. "
                    "Coefficients cannot be safely aligned to decision "
                    "variables."
                )

            ordered_row = [row[variable_name] for variable_name in variable_names]

            active_constraints.append(
                {
                    "name": name,
                    "type": constraint.get("type"),
                    "relation": constraint.get("relation", "<="),
                    "bound": constraint.get("bound"),
                    "coefficients": ordered_row,
                }
            )

            constraint_matrix.append(ordered_row)

            constraint_bounds.append(constraint.get("bound"))

        return {
            "variable_names": variable_names,
            "active_constraints": active_constraints,
            "excluded_constraints": excluded_constraints,
            "constraint_matrix": constraint_matrix,
            "constraint_bounds": constraint_bounds,
            "coefficient_estimation": resolved_estimation,
        }

    def _resolve_estimation(
        self,
        coefficient_estimation: dict | None,
    ) -> dict:
        """
        Fallback construction, not coefficient calculation -- same
        principle as ObjectiveFunctionBuilder._resolve_estimation.
        When no estimation was supplied at all, every constraint is
        excluded (no fabricated coefficients). When an estimation WAS
        supplied but a specific constraint has no evidence, that is
        the estimator's own legitimate answer and is handled per-row
        in build(), not here.
        """

        if coefficient_estimation is None:

            return {
                "coefficients": {},
                "confidence": 0.0,
                "method": self.FALLBACK_METHOD,
                "version": None,
                "ranking": [],
            }

        return coefficient_estimation