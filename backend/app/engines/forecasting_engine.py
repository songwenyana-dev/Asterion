import pandas as pd

from statsmodels.tsa.holtwinters import ExponentialSmoothing
from app.engines.target_selection_engine import TargetSelectionEngine


class ForecastingEngine:
    """
    Enterprise Forecasting Engine

    Automatically:

    • Detects time columns
    • Detects forecast targets
    • Builds baseline forecasts
    • Produces confidence estimates
    • Returns executive-ready output
    """

    FORECAST_PERIODS = 12

    def __init__(self):
        self.target_selector = TargetSelectionEngine()

    def forecast(
        self,
        dataframe: pd.DataFrame
    ) -> dict:

        time_column = self._find_time_column(dataframe)

        if time_column is None:

            return {
                "available": False,
                "reason": "No datetime column detected."
            }

        selection = self.target_selector.select_target(
            dataframe
        )

        target = selection["target"]

        df = dataframe.copy()

        df[time_column] = pd.to_datetime(df[time_column])

        df = df.sort_values(time_column)

        series = df[target].dropna()

        if len(series) < 8:

            return {
                "available": False,
                "reason": "Not enough historical observations."
            }

        model = ExponentialSmoothing(
            series,
            trend="add",
            seasonal=None,
            initialization_method="estimated",
        )

        fitted = model.fit()

        residuals = fitted.resid

        rmse = float(
            ((residuals ** 2).mean()) ** 0.5
)

        future = fitted.forecast(self.FORECAST_PERIODS)

        forecast = []

        last_date = df[time_column].iloc[-1]

        frequency = self._infer_frequency(df[time_column])

        for i, value in enumerate(future):

            prediction = round(float(value), 2)

forecast.append(

    {

        "period": str(
            last_date + frequency * (i + 1)
        ),

        "prediction": prediction,

        "lower_bound": round(
            prediction - rmse,
            2
        ),

        "upper_bound": round(
            prediction + rmse,
            2
        )

    }

)

        return {

    "available": True,

    "method": "Exponential Smoothing",

    "target": target,

    "target_confidence":
        selection["confidence"],

    "selection_reasons":
        selection["reasons"],

    "historical_observations":
        len(series),

    "forecast_periods":
        self.FORECAST_PERIODS,

    "forecast_rmse":
        round(rmse, 2),

    "business_summary":
        (
            f"Asterion forecasted '{target}' "
            f"using {len(series)} historical "
            "observations."
        ),

    "forecast":
        forecast,

}

   def _find_time_column(
    self,
    dataframe: pd.DataFrame
):

    keywords = [
        "date",
        "time",
        "timestamp",
        "year",
        "month",
        "day",
        "created",
        "updated",
    ]

    for column in dataframe.columns:

        name = column.lower()

        if any(keyword in name for keyword in keywords):
            return column

    for column in dataframe.columns:

        try:

            converted = pd.to_datetime(
                dataframe[column],
                errors="raise"
            )

            if converted.notna().sum() >= len(dataframe) * 0.8:
                return column

        except Exception:
            continue

    return None

    def _infer_frequency(
        self,
        dates
    ):

        frequency = pd.infer_freq(dates)

        if frequency is None:

            return pd.DateOffset(days=1)

        if frequency.startswith("M"):

            return pd.DateOffset(months=1)

        if frequency.startswith("Y"):

            return pd.DateOffset(years=1)

        if frequency.startswith("W"):

            return pd.DateOffset(weeks=1)

        return pd.DateOffset(days=1)