from __future__ import annotations

import pandas as pd


class ConstraintCoefficientEstimator:
    """
    Estimates which decision variable(s) a detected constraint
    actually governs, and at what rate.

    ConstraintCoefficientEstimator does not decide which columns are
    constraints (ConstraintDetector already answered that) and does
    not decide which variables are controllable
    (DecisionVariableDiscovery already answered that). It only
    determines the structural relationship between an already-detected
    constraint and the already-selected decision variables.

    V1 evidence rule: self-bound structural matching. A constraint
    column governs the decision variable of the same name, at a rate
    of 1.0, if and only if that exact column was also selected as a
    decision variable. This is deliberately conservative: it is the
    only relationship this dataset's structure actually proves. A
    constraint column that shares no name with any decision variable
    (e.g. "Demand" when the decision variables are "MarketingSpend",
    "StaffHours") has no structural evidence tying it to any specific
    variable, and is reported as such rather than guessed at with a
    uniform coefficient across everything -- which was the original
    bug this component exists to fix.

    Modeling true per-unit consumption rates (e.g. "each unit of
    Product A consumes 2 LaborHours") requires entity-indexed data
    this column-oriented architecture does not have. That belongs to
    a future Entity Optimization Engine, not V1.
    """

    VERSION = "1.0"
    METHOD = "Self-bound structural matching"

    SELF_BOUND_CONFIDENCE = 0.95
    NO_EVIDENCE_CONFIDENCE = 0.0

    def estimate(
        self,
        dataframe: pd.DataFrame,
        constraints: dict,
        variables: dict,
    ) -> dict:
        """
        Args:
            dataframe: The source dataset. Reserved for future,
                richer evidence rules (e.g. correlation-based
                coefficients); unused by the V1 self-bound rule,
                which needs only column names.
            constraints: Output of ConstraintDetector.detect().
            variables: Output of DecisionVariableDiscovery.discover().

        Returns:
            {
                "coefficients": {
                    constraint_name: {variable_name: float, ...} or {},
                    ...
                },
                "confidence": float,
                "method": str,
                "version": str,
                "ranking": [
                    {"constraint": str, "confidence": float, "reasons": [str, ...]},
                    ...
                ],
            }
        """

        constraint_entries = constraints.get("constraints", [])

        variable_names = [
            variable["name"]
            for variable in variables.get("variables", [])
        ]

        variable_name_set = set(variable_names)

        coefficients: dict[str, dict[str, float]] = {}

        ranking = []

        for constraint in constraint_entries:

            name = constraint["name"]

            if name in variable_name_set:

                row = {
                    variable_name: (1.0 if variable_name == name else 0.0)
                    for variable_name in variable_names
                }

                coefficients[name] = row

                confidence = self.SELF_BOUND_CONFIDENCE

                reasons = [
                    f"'{name}' is itself a decision variable; applying "
                    "a direct self-bound coefficient of 1.0."
                ]

            else:

                coefficients[name] = {}

                confidence = self.NO_EVIDENCE_CONFIDENCE

                reasons = [
                    f"No structural relationship found between '{name}' "
                    "and any decision variable. This constraint cannot "
                    "currently be modeled and will be excluded from the "
                    "solver."
                ]

            ranking.append(
                {
                    "constraint": name,
                    "confidence": confidence,
                    "reasons": reasons,
                }
            )

        global_confidence = (
            round(sum(item["confidence"] for item in ranking) / len(ranking), 2)
            if ranking
            else 0.0
        )

        return {
            "coefficients": coefficients,
            "confidence": global_confidence,
            "method": self.METHOD,
            "version": self.VERSION,
            "ranking": ranking,
        }