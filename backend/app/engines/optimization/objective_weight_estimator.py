from __future__ import annotations

import pandas as pd


class ObjectiveWeightEstimator:
    """
    Estimates how much emphasis each already-selected decision
    variable should receive when constructing the optimization
    objective.

    ObjectiveWeightEstimator does not decide which variables are
    eligible for optimization. It only assigns relative importance to
    variables that have already been selected by
    DecisionVariableDiscovery.

    Responsibility chain:
        ObjectiveDetector          -> What are we optimizing?
        DecisionVariableDiscovery  -> What can we change?
        ObjectiveWeightEstimator   -> How important is each variable?
        ObjectiveFunctionBuilder   -> Convert weights into coefficients.
        ModelBuilder                -> Encode the model for the solver.

    Weighting is evidence-based rather than derived from a single
    signal. Correlation with the objective is real evidence, but used
    alone it cannot distinguish a controllable lever from a variable
    that merely moves together with the objective (e.g. seasonal
    drift, or an unrelated confound). Each decision variable therefore
    accumulates a composite score from several independent evidence
    sources before weights are normalized.
    """

    VERSION = "1.0"
    METHOD = "Evidence-based weighting"

    EVIDENCE_WEIGHTS = {
        "statistical_relationship": 0.35,
        "business_relevance": 0.20,
        "variability": 0.15,
        "data_quality": 0.10,
        "discovery_confidence": 0.20,
    }

    STRONG_CORRELATION_THRESHOLD = 0.60
    MODERATE_CORRELATION_THRESHOLD = 0.30

    MINIMUM_ROWS_FOR_RELIABLE_CORRELATION = 5

    BASE_CONFIDENCE = 0.50
    SUFFICIENT_DATA_CONFIDENCE_BONUS = 0.20
    COMPLETE_DATA_CONFIDENCE_BONUS = 0.15
    CLEAR_RANKING_CONFIDENCE_BONUS = 0.15
    MAXIMUM_CONFIDENCE = 0.95

    CLEAR_RANKING_SPREAD_THRESHOLD = 0.05

    BASE_VARIABLE_CONFIDENCE = 0.50
    VARIABLE_SUFFICIENT_DATA_BONUS = 0.20
    VARIABLE_DATA_QUALITY_WEIGHT = 0.15
    VARIABLE_BUSINESS_RELEVANCE_BONUS = 0.15

    def estimate(
        self,
        dataframe: pd.DataFrame,
        objective: dict,
        variables: dict,
    ) -> dict:
        """
        Args:
            dataframe: The source dataset.
            objective: Raw objective dict from ObjectiveDetector,
                containing at least "objective" (the column name).
            variables: The full output of
                DecisionVariableDiscovery.discover(), containing
                "variables" (selected candidates) and "ranking"
                (full per-column scoring). The full object is
                accepted rather than a bare list so that evidence
                DecisionVariableDiscovery already computed (e.g. the
                "controllable business variable" reason) is reused
                rather than re-derived, and so future additions to
                that output (confidence, category, etc.) are
                automatically available here without an interface
                change.

        Returns:
            {
                "weights": {variable_name: float, ...},   # SIGNED. Magnitude
                                                             # reflects relative
                                                             # emphasis (magnitudes
                                                             # sum to 1.0). Sign
                                                             # reflects whether
                                                             # increasing this
                                                             # variable historically
                                                             # moved the objective
                                                             # up (+) or down (-).
                "confidence": float,                        # global estimate confidence
                "method": str,
                "version": str,
                "ranking": [
                    {
                        "variable": str,
                        "weight": float,
                        "score": float,
                        "confidence": float,                # per-variable confidence
                        "reasons": [str, ...],
                    },
                    ...
                ],
            }
        """

        objective_name = objective.get("objective")

        variable_entries = variables.get("variables", [])

        variable_names = [variable["name"] for variable in variable_entries]

        if not variable_names or objective_name is None:

            return {
                "weights": {},
                "confidence": 0.0,
                "method": self.METHOD,
                "version": self.VERSION,
                "ranking": [],
            }

        discovery_reasons_by_name = {
            entry["column"]: entry["reasons"]
            for entry in variables.get("ranking", [])
        }

        discovery_scores_by_name = {
            entry["column"]: entry["score"]
            for entry in variables.get("ranking", [])
        }

        row_count = len(dataframe)

        evidence = {
            name: self._gather_evidence(
                dataframe=dataframe,
                variable_name=name,
                objective_name=objective_name,
                row_count=row_count,
                discovery_reasons=discovery_reasons_by_name.get(name, []),
                discovery_score=discovery_scores_by_name.get(name, 0.0),
            )
            for name in variable_names
        }

        normalized_discovery = self._min_max_normalize(
            {name: evidence[name]["discovery_confidence_raw"] for name in variable_names}
        )

        normalized_variability = self._min_max_normalize(
            {name: evidence[name]["variability_raw"] for name in variable_names}
        )

        composite_scores = {
            name: (
                self.EVIDENCE_WEIGHTS["statistical_relationship"]
                * evidence[name]["statistical_relationship"]
                + self.EVIDENCE_WEIGHTS["business_relevance"]
                * evidence[name]["business_relevance"]
                + self.EVIDENCE_WEIGHTS["variability"]
                * normalized_variability[name]
                + self.EVIDENCE_WEIGHTS["data_quality"]
                * evidence[name]["data_quality"]
                + self.EVIDENCE_WEIGHTS["discovery_confidence"]
                * normalized_discovery[name]
            )
            for name in variable_names
        }

        magnitude_weights = self._normalize_to_weights(composite_scores)

        weights = {
            name: round(
                magnitude_weights[name] * evidence[name]["correlation_sign"],
                4,
            )
            for name in variable_names
        }

        global_confidence = self._estimate_global_confidence(
            row_count=row_count,
            evidence=evidence,
            composite_scores=composite_scores,
        )

        sufficient_rows = row_count >= self.MINIMUM_ROWS_FOR_RELIABLE_CORRELATION

        ranking = self._build_ranking(
            variable_names=variable_names,
            weights=weights,
            composite_scores=composite_scores,
            evidence=evidence,
            objective_name=objective_name,
            sufficient_rows=sufficient_rows,
        )

        return {
            "weights": weights,
            "confidence": round(global_confidence, 2),
            "method": self.METHOD,
            "version": self.VERSION,
            "ranking": ranking,
        }

    def _gather_evidence(
        self,
        dataframe: pd.DataFrame,
        variable_name: str,
        objective_name: str,
        row_count: int,
        discovery_reasons: list[str],
        discovery_score: float,
    ) -> dict:

        series = dataframe[variable_name]

        objective_series = dataframe[objective_name]

        signed_correlation = 0.0

        if row_count >= self.MINIMUM_ROWS_FOR_RELIABLE_CORRELATION:

            try:

                raw_correlation = series.corr(objective_series)

                if pd.notna(raw_correlation):

                    signed_correlation = float(raw_correlation)

            except Exception:

                signed_correlation = 0.0

        correlation = abs(signed_correlation)

        correlation_sign = 1.0 if signed_correlation >= 0 else -1.0

        business_relevance = (
            1.0
            if "controllable business variable" in discovery_reasons
            else 0.0
        )

        mean = series.mean()

        std = series.std()

        coefficient_of_variation = (
            abs(std / mean)
            if mean not in (0, None) and pd.notna(std)
            else 0.0
        )

        missing_ratio = series.isna().mean()

        data_quality = 1.0 - missing_ratio

        return {
            "statistical_relationship": correlation,
            "correlation_sign": correlation_sign,
            "business_relevance": business_relevance,
            "variability_raw": coefficient_of_variation,
            "data_quality": data_quality,
            "discovery_confidence_raw": discovery_score,
        }

    def _min_max_normalize(
        self,
        values: dict[str, float],
    ) -> dict[str, float]:

        if not values:
            return {}

        minimum = min(values.values())

        maximum = max(values.values())

        if maximum == minimum:

            return {name: 1.0 for name in values}

        return {
            name: (value - minimum) / (maximum - minimum)
            for name, value in values.items()
        }

    def _normalize_to_weights(
        self,
        composite_scores: dict[str, float],
    ) -> dict[str, float]:

        total = sum(composite_scores.values())

        variable_count = len(composite_scores)

        if total <= 0 or variable_count == 0:

            equal_weight = 1.0 / variable_count if variable_count else 0.0

            return {name: round(equal_weight, 4) for name in composite_scores}

        return {
            name: round(score / total, 4)
            for name, score in composite_scores.items()
        }

    def _estimate_global_confidence(
        self,
        row_count: int,
        evidence: dict,
        composite_scores: dict[str, float],
    ) -> float:
        """
        Answers: how much should I trust the estimator overall?
        """

        confidence = self.BASE_CONFIDENCE

        if row_count >= self.MINIMUM_ROWS_FOR_RELIABLE_CORRELATION:

            confidence += self.SUFFICIENT_DATA_CONFIDENCE_BONUS

        if all(item["data_quality"] == 1.0 for item in evidence.values()):

            confidence += self.COMPLETE_DATA_CONFIDENCE_BONUS

        scores = list(composite_scores.values())

        spread = max(scores) - min(scores) if scores else 0.0

        if spread >= self.CLEAR_RANKING_SPREAD_THRESHOLD:

            confidence += self.CLEAR_RANKING_CONFIDENCE_BONUS

        return min(confidence, self.MAXIMUM_CONFIDENCE)

    def _estimate_variable_confidence(
        self,
        variable_evidence: dict,
        sufficient_rows: bool,
    ) -> float:
        """
        Answers: how much should I trust this particular weight?

        Distinct from global confidence: a dataset can be large and
        reliable overall (high global confidence) while a specific
        variable still has weak individual evidence (e.g. no business
        keyword match and a middling correlation), and vice versa.
        """

        confidence = self.BASE_VARIABLE_CONFIDENCE

        if sufficient_rows:

            confidence += self.VARIABLE_SUFFICIENT_DATA_BONUS

        confidence += (
            self.VARIABLE_DATA_QUALITY_WEIGHT
            * variable_evidence["data_quality"]
        )

        if variable_evidence["business_relevance"] == 1.0:

            confidence += self.VARIABLE_BUSINESS_RELEVANCE_BONUS

        return round(min(confidence, self.MAXIMUM_CONFIDENCE), 2)

    def _build_ranking(
        self,
        variable_names: list[str],
        weights: dict[str, float],
        composite_scores: dict[str, float],
        evidence: dict,
        objective_name: str,
        sufficient_rows: bool,
    ) -> list[dict]:

        ranking = []

        for name in variable_names:

            reasons = []

            correlation = evidence[name]["statistical_relationship"]

            direction_word = (
                "positive"
                if evidence[name]["correlation_sign"] > 0
                else "negative"
            )

            if correlation >= self.STRONG_CORRELATION_THRESHOLD:

                reasons.append(
                    f"Strong {direction_word} historical relationship with "
                    f"{objective_name}."
                )

            elif correlation >= self.MODERATE_CORRELATION_THRESHOLD:

                reasons.append(
                    f"Moderate {direction_word} historical relationship with "
                    f"{objective_name}."
                )

            if evidence[name]["business_relevance"] == 1.0:

                reasons.append(
                    "Business-relevant variable name."
                )

            if evidence[name]["data_quality"] == 1.0:

                reasons.append(
                    "No missing values."
                )

            if not reasons:

                reasons.append(
                    "Limited independent evidence; weighted primarily on "
                    "discovery confidence."
                )

            ranking.append(
                {
                    "variable": name,
                    "weight": weights[name],
                    "score": round(composite_scores[name], 4),
                    "confidence": self._estimate_variable_confidence(
                        variable_evidence=evidence[name],
                        sufficient_rows=sufficient_rows,
                    ),
                    "reasons": reasons,
                }
            )

        ranking.sort(key=lambda item: item["weight"], reverse=True)

        return ranking