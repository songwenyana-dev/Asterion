from __future__ import annotations

import pandas as pd

from statsmodels.tsa.holtwinters import ExponentialSmoothing

from app.engines.target_selection_engine import TargetSelectionEngine


class ForecastingEngine:
    """
    Enterprise Forecasting Engine

    Responsibilities
    ----------------
    • Detect datetime columns automatically
    • Select the most appropriate forecasting target
    • Build a baseline time-series forecast
    • Estimate forecast uncertainty
    • Produce executive-ready metadata
    """

    FORECAST_PERIODS = 12

    def __init__(self):

        self.target_selector = TargetSelectionEngine()

    def forecast(
        self,
        dataframe: pd.DataFrame,
    ) -> dict:

        time_column = self._find_time_column(dataframe)

        if time_column is None:

            return {
                "available": False,
                "reason": "No datetime column detected.",
            }

        selection = self.target_selector.select_target(
            dataframe
        )

        target = selection["target"]

        if target is None:

            return {
                "available": False,
                "reason": "No suitable forecasting target detected.",
            }

        if not pd.api.types.is_numeric_dtype(dataframe[target]):

            return {
                "available": False,
                "reason": (
                    f"Selected target '{target}' is not numeric "
                    "and cannot be forecasted."
                ),
            }

        df = dataframe.copy()

        df[time_column] = pd.to_datetime(
            df[time_column],
            errors="coerce",
        )

        df = df.dropna(
            subset=[time_column]
        )

        df = df.sort_values(
            time_column
        )

        series = df[target].dropna()

        if len(series) < 8:

            return {
                "available": False,
                "reason": "Not enough historical observations.",
            }

        try:

            model = ExponentialSmoothing(
                series,
                trend="add",
                seasonal=None,
                initialization_method="estimated",
            )

            fitted = model.fit()

        except Exception as exc:

            return {
                "available": False,
                "reason": f"Forecast model failed: {exc}",
            }

        residuals = fitted.resid.dropna()

        if len(residuals) == 0:
            rmse = 0.0
        else:
            rmse = float(
                ((residuals ** 2).mean()) ** 0.5
            )

        future = fitted.forecast(
            self.FORECAST_PERIODS
        )

        frequency = self._infer_frequency(
            df[time_column]
        )

        last_date = df[time_column].iloc[-1]

        forecast = []

        for period, prediction in enumerate(future, start=1):

            prediction = float(prediction)

            forecast.append(

                {

                    "period": str(
                        last_date + frequency * period
                    ),

                    "prediction": round(
                        prediction,
                        2,
                    ),

                    "lower_bound": round(
                        prediction - rmse,
                        2,
                    ),

                    "upper_bound": round(
                        prediction + rmse,
                        2,
                    ),

                }

            )

        return {

            "available": True,

            "method": "Exponential Smoothing",

            "target": target,

            "target_confidence":
                selection["confidence"],

            "selection_reasons":
                selection["reasoning"],

            "historical_observations":
                len(series),

            "forecast_periods":
                self.FORECAST_PERIODS,

            "forecast_rmse":
                round(rmse, 2),

            "business_summary": (
                f"Asterion forecasted '{target}' "
                f"using {len(series)} historical observations."
            ),

            "forecast":
                forecast,

        }

    def _find_time_column(
        self,
        dataframe: pd.DataFrame,
    ) -> str | None:
        """
        Attempts to identify the datetime column.

        Strategy
        --------
        1. Search common datetime keywords.
        2. Attempt automatic datetime conversion.
        """

        keywords = [
            "date",
            "time",
            "timestamp",
            "datetime",
            "created",
            "updated",
            "year",
            "month",
            "day",
        ]

        for column in dataframe.columns:

            name = column.lower()

            if any(keyword in name for keyword in keywords):
                return column

        for column in dataframe.columns:

            try:

                converted = pd.to_datetime(
                    dataframe[column],
                    errors="raise",
                )

                if converted.notna().sum() >= len(dataframe) * 0.8:
                    return column

            except Exception:
                continue

        return None

    def _infer_frequency(
        self,
        dates: pd.Series,
    ) -> pd.DateOffset:
        """
        Infers the spacing between observations.

        Falls back to one day when the frequency
        cannot be inferred.
        """

        frequency = pd.infer_freq(dates)

        if frequency is None:
            return pd.DateOffset(days=1)

        frequency = frequency.upper()

        if frequency.startswith("D"):
            return pd.DateOffset(days=1)

        if frequency.startswith("W"):
            return pd.DateOffset(weeks=1)

        if frequency.startswith("M"):
            return pd.DateOffset(months=1)

        if frequency.startswith("Q"):
            return pd.DateOffset(months=3)

        if frequency.startswith("Y") or frequency.startswith("A"):
            return pd.DateOffset(years=1)

        if frequency.startswith("H"):
            return pd.DateOffset(hours=1)

        if frequency.startswith("T") or frequency.startswith("MIN"):
            return pd.DateOffset(minutes=1)

        return pd.DateOffset(days=1)