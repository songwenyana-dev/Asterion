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


class PredictiveEngine:
    """
    Enterprise Predictive Intelligence Engine.

    Automatically:

    • Detects a prediction target
    • Determines problem type
    • Builds a baseline model
    • Evaluates performance
    • Explains feature importance
    """

    def predict(self, dataframe: pd.DataFrame) -> dict:

        numeric = dataframe.select_dtypes(include="number").columns.tolist()

        if len(numeric) < 2:
            return {
                "available": False,
                "reason": "Not enough numeric columns for predictive modelling."
            }

        target = numeric[-1]

        X = dataframe.drop(columns=[target])
        y = dataframe[target]

        numeric_features = X.select_dtypes(include="number").columns.tolist()
        categorical_features = X.select_dtypes(exclude="number").columns.tolist()

        numeric_transformer = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median"))
            ]
        )

        categorical_transformer = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("encoder", OneHotEncoder(handle_unknown="ignore"))
            ]
        )

        preprocessor = ColumnTransformer(
            transformers=[
                ("num", numeric_transformer, numeric_features),
                ("cat", categorical_transformer, categorical_features),
            ]
        )

        unique_values = y.nunique()

        regression = unique_values > 10

        if regression:

            model = RandomForestRegressor(
                n_estimators=100,
                random_state=42
            )

            problem = "Regression"

        else:

            model = RandomForestClassifier(
                n_estimators=100,
                random_state=42
            )

            problem = "Classification"

        pipeline = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("model", model),
            ]
        )

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.20,
            random_state=42,
        )

        pipeline.fit(X_train, y_train)

        predictions = pipeline.predict(X_test)

        if regression:

            rmse = mean_squared_error(
                y_test,
                predictions,
                squared=False,
            )

            mae = mean_absolute_error(
                y_test,
                predictions,
            )

            try:
                r2 = r2_score(
                    y_test,
                    predictions,
                )
            except Exception:
                r2 = None

            metrics = {
                "rmse": round(float(rmse), 3),
                "mae": round(float(mae), 3),
                "r2": None if r2 is None else round(float(r2), 3),
            }

        else:

            accuracy = accuracy_score(
                y_test,
                predictions,
            )

            f1 = f1_score(
                y_test,
                predictions,
                average="weighted",
            )

            metrics = {
                "accuracy": round(float(accuracy), 3),
                "f1_score": round(float(f1), 3),
            }

        transformed_features = []

        transformed_features.extend(numeric_features)

        if categorical_features:

            encoder = pipeline.named_steps[
                "preprocessor"
            ].named_transformers_[
                "cat"
            ].named_steps[
                "encoder"
            ]

            transformed_features.extend(
                encoder.get_feature_names_out(
                    categorical_features
                )
            )

        importance = pipeline.named_steps[
            "model"
        ].feature_importances_

        feature_importance = []

        for feature, score in zip(
            transformed_features,
            importance
        ):
            feature_importance.append(
                {
                    "feature": feature,
                    "importance": round(
                        float(score),
                        4
                    )
                }
            )

        feature_importance.sort(
            key=lambda x: x["importance"],
            reverse=True
        )

        return {

            "available": True,

            "problem_type": problem,

            "target": target,

            "model":

                type(model).__name__,

            "metrics":

                metrics,

            "top_features":

                feature_importance[:10]

        }