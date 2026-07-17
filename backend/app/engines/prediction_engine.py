import pandas as pd

from sklearn.linear_model import LinearRegression


class PredictionEngine:
    """
    Handles predictive modelling within Asterion.
    """

    def train(self, df: pd.DataFrame, target: str) -> dict:

        if target not in df.columns:
            return {
                "success": False,
                "message": "Target column not found."
            }

        numeric_df = df.select_dtypes(include="number")

        if target not in numeric_df.columns:
            return {
                "success": False,
                "message": "Target must be numeric."
            }

        features = numeric_df.drop(columns=[target])

        if features.shape[1] == 0:
            return {
                "success": False,
                "message": "No numeric feature columns available."
            }

        model = LinearRegression()

        model.fit(features, numeric_df[target])

        return {
            "success": True,
            "model": "Linear Regression",
            "target": target,
            "feature_count": len(features.columns),
            "features": features.columns.tolist(),
            "coefficients": model.coef_.tolist(),
            "intercept": float(model.intercept_)
        }