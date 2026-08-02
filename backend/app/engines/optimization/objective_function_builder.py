from __future__ import annotations

import pandas as pd


class ObjectiveFunctionBuilder:
    """
    Constructs the business objective function from a detected
    objective, its decision variables, and an (optional) weight
    estimation produced by ObjectiveWeightEstimator.

    This class deals only in business language. It has no knowledge
    of SciPy, linprog, or any solver-specific mathematics (such as
    sign flipping for maximize/minimize). That translation is owned
    exclusively by ModelBuilder.

    It also does not determine variable importance itself. Weights
    are owned exclusively by ObjectiveWeightEstimator; this class
    only converts an already-produced weight_estimation into an
    ordered coefficient vector aligned with variable_names, and
    embeds the estimation in its output so the objective function is
    self-contained: anyone reading it can see exactly how it was
    constructed.

    Architectural rule for this Estimator -> Builder pair, and for
    every future one (e.g. ConstraintCoefficientEstimator ->
    ConstraintMatrixBuilder):

        - The Estimator owns real evidence, scores, rankings,
          confidence, and explainability derived from data.
        - The Builder owns assembly, ordering, validation, and
          fallback behavior when no estimator output is available.

    ObjectiveFunctionBuilder never estimates weights or confidence
    from data. It may construct fallback metadata when no estimation
    is supplied so that the optimization pipeline remains
    structurally valid and degrades gracefully -- but that fallback
    metadata describes a placeholder the builder itself generated
    (analogous to an API returning {"status": "not_available"}), not
    a calculation. It does not own estimation; it owns fallback
    construction. Those are different responsibilities, and this
    class must never depend on ObjectiveWeightEstimator existing --
    it can be built, tested, and used with weight_estimation=None
    entirely on its own.
    """

    DEFAULT_WEIGHT = 1.0

    FALLBACK_CONFIDENCE = 0.25

    FALLBACK_METHOD = (
        "Fallback equal weighting: no weight estimation was "
        "supplied, or it produced no weights."
    )

    def build(
        self,
        objective: dict,
        variables: dict,
        weight_estimation: dict | None = None,
    ) -> dict:
        """
        Mechanical pipeline only:

            weight_estimation
                    |
            extract weights
                    |
            align to variable_names
                    |
            produce coefficients
                    |
            return objective_function

        This method does not compute confidence, does not compute
        reasons, and does not interpret correlations or business
        semantics. All of that is owned exclusively by
        ObjectiveWeightEstimator and lives in exactly one place:
        the embedded weight_estimation object. This class never
        duplicates confidence, method, version, or ranking into a
        second, top-level location.

        Args:
            objective: Raw objective dict from ObjectiveDetector.
            variables: Output of DecisionVariableDiscovery.discover().
            weight_estimation: Output of ObjectiveWeightEstimator.estimate(),
                or None if no estimation is available.

        Returns:
            {
                "objective_name": str | None,
                "direction": str | None,
                "variable_names": list[str],
                "coefficients": list[float],
                "weight_estimation": dict,   # always present, never None;
                                              # sole source of confidence,
                                              # method, version, ranking
            }
        """

        variable_names = [
            variable["name"]
            for variable in variables["variables"]
        ]

        resolved_estimation = self._resolve_estimation(weight_estimation)

        weights = resolved_estimation["weights"]

        if not weights:

            coefficients = [
                self.DEFAULT_WEIGHT
                for _ in variable_names
            ]

        else:

            missing = [
                name
                for name in variable_names
                if name not in weights
            ]

            if missing:

                raise ValueError(
                    "Weight estimation is missing weights for decision "
                    f"variables {missing}. Coefficients cannot be safely "
                    "aligned to decision variables."
                )

            coefficients = [
                weights[name]
                for name in variable_names
            ]

        return {
            "objective_name": objective.get("objective"),
            "direction": objective.get("direction"),
            "variable_names": variable_names,
            "coefficients": coefficients,
            "weight_estimation": resolved_estimation,
        }

    def _resolve_estimation(
        self,
        weight_estimation: dict | None,
    ) -> dict:
        """
        Normalizes a possibly-absent weight_estimation into a
        consistent shape, so downstream consumers of
        objective_function["weight_estimation"] never have to
        None-check.

        This is fallback construction, not confidence calculation:
        FALLBACK_CONFIDENCE and FALLBACK_METHOD are static builder
        defaults describing "no estimation was available," the same
        way an API response might describe its own unavailable state.
        No evidence is evaluated and no score is derived here.

        Note the condition below checks only for weight_estimation
        being None, not for it being empty. An estimator that ran and
        correctly found nothing to weight (e.g. no objective or no
        decision variables) still returns a real, self-describing
        result -- confidence 0.0, its own method/version, an empty
        ranking. That is a legitimate answer from
        ObjectiveWeightEstimator and must be passed through as-is,
        not silently overwritten with this builder's "nothing was
        supplied" fallback text, which would misrepresent what
        actually happened.
        """

        if weight_estimation is None:

            return {
                "weights": {},
                "confidence": self.FALLBACK_CONFIDENCE,
                "method": self.FALLBACK_METHOD,
                "version": None,
                "ranking": [],
            }

        return weight_estimation