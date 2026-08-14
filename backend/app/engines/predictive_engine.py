from __future__ import annotations

import warnings
from typing import Any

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
    precision_score,
    r2_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from app.engines.target_selection_engine import TargetSelectionEngine

warnings.filterwarnings("ignore")


class PredictiveEngine:
    """
    Enterprise Predictive Intelligence Engine.

    Orchestrates target selection, preprocessing, model training,
    evaluation, and feature importance extraction for automated
    machine learning on arbitrary tabular datasets.
    """

    MIN_ROWS_REQUIRED = 4
    MIN_ROWS_FOR_SPLIT = 20
    RANDOM_STATE = 42
    TEST_SIZE = 0.2
    MAX_TOP_FEATURES = 10

    def __init__(self) -> None:
        self.target_selection_engine = TargetSelectionEngine()

    def predict(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        """
        Run the full predictive intelligence pipeline on a dataset.
        """

        try:
            return self._run_pipeline(dataframe)
        except Exception as exc:
            return self._unavailable_response(
                reason=f"Predictive analysis failed: {exc}"
            )

    # ------------------------------------------------------------------
    # Pipeline
    # ------------------------------------------------------------------

    def _run_pipeline(self, dataframe: pd.DataFrame) -> dict[str, Any]:

        if dataframe is None or dataframe.empty:
            return self._unavailable_response(
                reason="Dataset is empty. Predictive analysis requires data."
            )

        if len(dataframe) < self.MIN_ROWS_REQUIRED:
            return self._unavailable_response(
                reason=(
                    f"Dataset has only {len(dataframe)} rows. "
                    f"At least {self.MIN_ROWS_REQUIRED} rows are required "
                    "for predictive analysis."
                )
            )

        selection = self.target_selection_engine.select_target(dataframe)

        target = selection.get("target")
        problem_type = selection.get("problem_type")

        if not target or target not in dataframe.columns:
            return self._unavailable_response(
                reason="No suitable prediction target could be identified.",
                target_confidence=selection.get("confidence", 0.0),
                target_reasoning=selection.get("reasoning", []),
                target_rankings=selection.get("rankings", []),
            )

        working_df = dataframe.dropna(subset=[target]).copy()

        if len(working_df) < self.MIN_ROWS_REQUIRED:
            return self._unavailable_response(
                reason=(
                    "Insufficient non-missing target values for "
                    "reliable model training."
                ),
                target=target,
                problem_type=problem_type,
                target_confidence=selection.get("confidence", 0.0),
                target_reasoning=selection.get("reasoning", []),
                target_rankings=selection.get("rankings", []),
            )

        feature_df = working_df.drop(columns=[target])
        target_series = working_df[target]

        if feature_df.shape[1] == 0:
            return self._unavailable_response(
                reason="No feature columns remain after removing the target.",
                target=target,
                problem_type=problem_type,
                target_confidence=selection.get("confidence", 0.0),
                target_reasoning=selection.get("reasoning", []),
                target_rankings=selection.get("rankings", []),
            )

        if problem_type == "Classification":
            target_series, class_ok = self._prepare_classification_target(
                target_series
            )
            if not class_ok:
                return self._unavailable_response(
                    reason=(
                        "Target column does not have enough examples "
                        "per class for classification."
                    ),
                    target=target,
                    problem_type=problem_type,
                    target_confidence=selection.get("confidence", 0.0),
                    target_reasoning=selection.get("reasoning", []),
                    target_rankings=selection.get("rankings", []),
                )

        numeric_features = feature_df.select_dtypes(
            include=["number", "bool"]
        ).columns.tolist()

        categorical_features = feature_df.select_dtypes(
            include=["string", "object", "category"]
        ).columns.tolist()

        if not numeric_features and not categorical_features:
            return self._unavailable_response(
                reason="No usable feature columns were found in the dataset.",
                target=target,
                problem_type=problem_type,
                target_confidence=selection.get("confidence", 0.0),
                target_reasoning=selection.get("reasoning", []),
                target_rankings=selection.get("rankings", []),
            )

        categorical_features = self._filter_high_cardinality(
            feature_df, categorical_features
        )

        preprocessor = self._build_preprocessor(
            numeric_features, categorical_features
        )

        model = self._select_model(problem_type)

        pipeline = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("model", model),
            ]
        )

        can_split = len(working_df) >= self.MIN_ROWS_FOR_SPLIT

        if can_split:
            stratify = (
                target_series
                if problem_type == "Classification"
                and self._is_stratifiable(target_series)
                else None
            )

            try:
                x_train, x_test, y_train, y_test = train_test_split(
                    feature_df,
                    target_series,
                    test_size=self.TEST_SIZE,
                    random_state=self.RANDOM_STATE,
                    stratify=stratify,
                )
            except ValueError:
                x_train, x_test, y_train, y_test = train_test_split(
                    feature_df,
                    target_series,
                    test_size=self.TEST_SIZE,
                    random_state=self.RANDOM_STATE,
                    stratify=None,
                )
        else:
            x_train, x_test, y_train, y_test = (
                feature_df,
                feature_df,
                target_series,
                target_series,
            )

        pipeline.fit(x_train, y_train)

        predictions = pipeline.predict(x_test)

        metrics = self._evaluate(
            problem_type=problem_type,
            y_true=y_test,
            y_pred=predictions,
            evaluated_on_training_data=not can_split,
        )

        top_features = self._extract_feature_importance(
            pipeline=pipeline,
            numeric_features=numeric_features,
            categorical_features=categorical_features,
        )

        return {
            "available": True,
            "target": target,
            "problem_type": problem_type,
            "model": type(model).__name__,
            "metrics": metrics,
            "top_features": top_features,
            "target_confidence": selection.get("confidence", 0.0),
            "target_reasoning": selection.get("reasoning", []),
            "target_rankings": selection.get("rankings", []),
        }

    # ------------------------------------------------------------------
    # Preprocessing
    # ------------------------------------------------------------------

    def _build_preprocessor(
        self,
        numeric_features: list[str],
        categorical_features: list[str],
    ) -> ColumnTransformer:

        transformers = []

        if numeric_features:
            numeric_pipeline = Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="median")),
                ]
            )
            transformers.append(
                ("numeric", numeric_pipeline, numeric_features)
            )

        if categorical_features:
            categorical_pipeline = Pipeline(
                steps=[
                    (
                        "imputer",
                        SimpleImputer(strategy="most_frequent"),
                    ),
                    (
                        "encoder",
                        OneHotEncoder(
                            handle_unknown="ignore",
                            sparse_output=False,
                        ),
                    ),
                ]
            )
            transformers.append(
                ("categorical", categorical_pipeline, categorical_features)
            )

        return ColumnTransformer(
            transformers=transformers,
            remainder="drop",
        )

    def _filter_high_cardinality(
        self,
        feature_df: pd.DataFrame,
        categorical_features: list[str],
        max_unique_ratio: float = 0.9,
        max_unique_absolute: int = 100,
    ) -> list[str]:

        filtered = []

        for column in categorical_features:
            unique_count = feature_df[column].nunique(dropna=True)
            ratio = unique_count / max(len(feature_df), 1)

            if unique_count <= max_unique_absolute and ratio <= max_unique_ratio:
                filtered.append(column)

        return filtered

    # ------------------------------------------------------------------
    # Model selection
    # ------------------------------------------------------------------

    def _select_model(self, problem_type: str):

        if problem_type == "Classification":
            return RandomForestClassifier(
                n_estimators=200,
                max_depth=None,
                min_samples_leaf=1,
                random_state=self.RANDOM_STATE,
                n_jobs=-1,
            )

        return RandomForestRegressor(
            n_estimators=200,
            max_depth=None,
            min_samples_leaf=1,
            random_state=self.RANDOM_STATE,
            n_jobs=-1,
        )

    # ------------------------------------------------------------------
    # Target preparation
    # ------------------------------------------------------------------

    def _prepare_classification_target(
        self, target_series: pd.Series
    ) -> tuple[pd.Series, bool]:

        cleaned = target_series.astype(str)
        value_counts = cleaned.value_counts()

        viable_classes = value_counts[value_counts >= 2].index
        if len(viable_classes) < 2:
            return cleaned, False

        mask = cleaned.isin(viable_classes)
        if mask.sum() < self.MIN_ROWS_REQUIRED:
            return cleaned, False

        return cleaned, True

    def _is_stratifiable(self, target_series: pd.Series) -> bool:

        value_counts = target_series.value_counts()
        return bool(len(value_counts) >= 2 and value_counts.min() >= 2)

    # ------------------------------------------------------------------
    # Evaluation
    # ------------------------------------------------------------------

    def _evaluate(
        self,
        problem_type: str,
        y_true: pd.Series,
        y_pred: np.ndarray,
        evaluated_on_training_data: bool,
    ) -> dict[str, Any]:

        metrics: dict[str, Any] = {
            "evaluated_on_training_data": evaluated_on_training_data,
            "sample_size": int(len(y_true)),
        }

        if problem_type == "Classification":
            metrics["accuracy"] = round(
                float(accuracy_score(y_true, y_pred)), 4
            )
            metrics["precision"] = round(
                float(
                    precision_score(
                        y_true,
                        y_pred,
                        average="weighted",
                        zero_division=0,
                    )
                ),
                4,
            )
            metrics["recall"] = round(
                float(
                    recall_score(
                        y_true,
                        y_pred,
                        average="weighted",
                        zero_division=0,
                    )
                ),
                4,
            )
            metrics["f1_score"] = round(
                float(
                    f1_score(
                        y_true,
                        y_pred,
                        average="weighted",
                        zero_division=0,
                    )
                ),
                4,
            )
        else:
            mse = mean_squared_error(y_true, y_pred)
            metrics["mae"] = round(float(mean_absolute_error(y_true, y_pred)), 4)
            metrics["rmse"] = round(float(np.sqrt(mse)), 4)

            if len(y_true) >= 2 and float(np.var(y_true)) > 0:
                metrics["r2_score"] = round(float(r2_score(y_true, y_pred)), 4)
            else:
                metrics["r2_score"] = None

        return metrics

    # ------------------------------------------------------------------
    # Feature importance
    # ------------------------------------------------------------------

    def _extract_feature_importance(
        self,
        pipeline: Pipeline,
        numeric_features: list[str],
        categorical_features: list[str],
    ) -> list[dict[str, Any]]:

        try:
            model = pipeline.named_steps["model"]
            preprocessor = pipeline.named_steps["preprocessor"]

            importances = getattr(model, "feature_importances_", None)
            if importances is None:
                return []

            feature_names = self._get_feature_names(
                preprocessor, numeric_features, categorical_features
            )

            if len(feature_names) != len(importances):
                return []

            ranked = sorted(
                zip(feature_names, importances),
                key=lambda pair: pair[1],
                reverse=True,
            )

            top_features = []
            for name, importance in ranked[: self.MAX_TOP_FEATURES]:
                top_features.append(
                    {
                        "feature": self._clean_feature_name(name),
                        "importance": round(float(importance), 4),
                    }
                )

            return top_features

        except Exception:
            return []

    def _get_feature_names(
        self,
        preprocessor: ColumnTransformer,
        numeric_features: list[str],
        categorical_features: list[str],
    ) -> list[str]:

        names: list[str] = []

        for transformer_name, _, columns in preprocessor.transformers_:
            if transformer_name == "numeric":
                names.extend(columns)
            elif transformer_name == "categorical":
                encoder = preprocessor.named_transformers_[
                    "categorical"
                ].named_steps["encoder"]
                names.extend(encoder.get_feature_names_out(columns).tolist())

        return names

    def _clean_feature_name(self, name: str) -> str:

        if "_" in name:
            parts = name.split("_")
            if len(parts) > 1:
                return name

        return name

    # ------------------------------------------------------------------
    # Fallback response
    # ------------------------------------------------------------------

    def _unavailable_response(
        self,
        reason: str,
        target: str | None = None,
        problem_type: str | None = None,
        target_confidence: float = 0.0,
        target_reasoning: list[str] | None = None,
        target_rankings: list[dict] | None = None,
    ) -> dict[str, Any]:

        return {
            "available": False,
            "target": target,
            "problem_type": problem_type,
            "model": None,
            "metrics": {"reason": reason},
            "top_features": [],
            "target_confidence": target_confidence,
            "target_reasoning": target_reasoning or [],
            "target_rankings": target_rankings or [],
        }