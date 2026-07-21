import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from app.engines.target_selection_engine import TargetSelectionEngine


class MachineLearningEngine:
    """
    Enterprise AutoML Engine.

    Automatically:

    • Intelligently selects the prediction target
    • Determines regression vs classification
    • Prepares the dataset
    • Trains a Random Forest model
    • Evaluates performance
    • Calculates feature importance
    """

    def __init__(self):

        self.target_selector = TargetSelectionEngine()

    def train(self, dataframe: pd.DataFrame) -> dict:

        # -------------------------------------------------
        # Intelligent Target Selection
        # -------------------------------------------------

        selection = self.target_selector.select_target(
            dataframe
        )

        target = selection["target"]

        problem_type = selection["problem_type"]

        # -------------------------------------------------
        # Prepare Features
        # -------------------------------------------------

        X = dataframe.drop(columns=[target])

        y = dataframe[target]

        numeric_features = list(
            X.select_dtypes(include="number").columns
        )

        categorical_features = list(
            X.select_dtypes(exclude="number").columns
        )

        numeric_pipeline = Pipeline(
            [
                (
                    "imputer",
                    SimpleImputer(strategy="median"),
                )
            ]
        )

        categorical_pipeline = Pipeline(
            [
                (
                    "imputer",
                    SimpleImputer(strategy="most_frequent"),
                ),
                (
                    "encoder",
                    OneHotEncoder(handle_unknown="ignore"),
                ),
            ]
        )

        preprocessor = ColumnTransformer(
            [
                (
                    "num",
                    numeric_pipeline,
                    numeric_features,
                ),
                (
                    "cat",
                    categorical_pipeline,
                    categorical_features,
                ),
            ]
        )

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.2,
            random_state=42,
        )

        regression = problem_type == "Regression"

        if regression:

            model = RandomForestRegressor(
                random_state=42
            )

        else:

            model = RandomForestClassifier(
                random_state=42
            )

        pipeline = Pipeline(
            [
                (
                    "preprocessor",
                    preprocessor,
                ),
                (
                    "model",
                    model,
                ),
            ]
        )

        pipeline.fit(
            X_train,
            y_train,
        )

        predictions = pipeline.predict(
            X_test
        )

        # -------------------------------------------------
        # Model Evaluation
        # -------------------------------------------------

        if regression:

            metrics = {

                "r2": float(
                    r2_score(
                        y_test,
                        predictions,
                    )
                ),

                "mae": float(
                    mean_absolute_error(
                        y_test,
                        predictions,
                    )
                ),

                "rmse": float(
                    np.sqrt(
                        mean_squared_error(
                            y_test,
                            predictions,
                        )
                    )
                ),

            }

        else:

            metrics = {

                "accuracy": float(
                    accuracy_score(
                        y_test,
                        predictions,
                    )
                ),

                "f1_score": float(
                    f1_score(
                        y_test,
                        predictions,
                        average="weighted",
                    )
                ),

            }

        # -------------------------------------------------
        # Feature Importance
        # -------------------------------------------------

        model_object = pipeline.named_steps["model"]

        transformed_columns = pipeline.named_steps[
            "preprocessor"
        ].get_feature_names_out()

        importances = model_object.feature_importances_

        feature_importance = []

        for name, score in zip(
            transformed_columns,
            importances,
        ):

            feature_importance.append(
                {
                    "feature": str(name),
                    "importance": float(score),
                }
            )

        feature_importance = sorted(
            feature_importance,
            key=lambda x: x["importance"],
            reverse=True,
        )

        # -------------------------------------------------
        # Return Intelligence
        # -------------------------------------------------

        return {

            "trained": True,

            "target": target,

            "problem_type": problem_type,

            "model":
                "RandomForestRegressor"
                if regression
                else "RandomForestClassifier",

            "metrics": metrics,

            "feature_importance": feature_importance[:15],

            # Explainable Target Selection
            "target_selection": selection,

            "target_confidence": selection["confidence"],

            "target_reasoning": selection["reasoning"],

            "target_rankings": selection["rankings"],

        }