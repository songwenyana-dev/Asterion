from __future__ import annotations

import pandas as pd


class ObjectiveFunctionBuilder:
    """
    Constructs the mathematical objective function from
    discovered decision variables.
    """

    def build(
        self,
        dataframe: pd.DataFrame,
        variables: dict,
    ) -> dict:

        return {
            "objective_name": None,
            "direction": "maximize",
            "coefficients": [],
            "confidence": 0.0,
            "reasons": [],
        }