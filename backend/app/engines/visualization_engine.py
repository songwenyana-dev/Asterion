import pandas as pd


class VisualizationEngine:
    """
    Generates visualization metadata for the frontend.
    """

    def generate(self, df: pd.DataFrame) -> dict:

        numeric_columns = (
            df.select_dtypes(include="number")
            .columns
            .tolist()
        )

        categorical_columns = (
            df.select_dtypes(exclude="number")
            .columns
            .tolist()
        )

        histograms = []
        boxplots = []
        bar_charts = []
        scatter_plots = []
        correlation_heatmap = None

        # Histograms & Box Plots
        for column in numeric_columns:

            histograms.append(column)

            boxplots.append(column)

        # Bar Charts
        for column in categorical_columns:

            bar_charts.append(column)

        # Scatter Plots
        if len(numeric_columns) >= 2:

            for i in range(len(numeric_columns)):

                for j in range(i + 1, len(numeric_columns)):

                    scatter_plots.append({
                        "x": numeric_columns[i],
                        "y": numeric_columns[j]
                    })

        # Correlation Heatmap
        if len(numeric_columns) >= 2:

            correlation_heatmap = {
                "columns": numeric_columns
            }

        return {
            "histograms": histograms,
            "boxplots": boxplots,
            "bar_charts": bar_charts,
            "scatter_plots": scatter_plots,
            "correlation_heatmap": correlation_heatmap,
        }