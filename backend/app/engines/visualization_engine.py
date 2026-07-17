import pandas as pd


class VisualizationEngine:
    """
    Determines the most appropriate visualizations
    for a dataset.
    """

    def generate(self, df: pd.DataFrame) -> dict:

        visualizations = []

        numeric_columns = df.select_dtypes(include="number").columns.tolist()

        categorical_columns = df.select_dtypes(
            exclude="number"
        ).columns.tolist()

        # Histograms
        for column in numeric_columns:
            visualizations.append({
                "type": "histogram",
                "column": column,
                "title": f"{column} Distribution"
            })

        # Bar Charts
        for column in categorical_columns:
            visualizations.append({
                "type": "bar",
                "column": column,
                "title": f"{column} Counts"
            })

        # Correlation Heatmap
        if len(numeric_columns) >= 2:
            visualizations.append({
                "type": "correlation_heatmap",
                "columns": numeric_columns,
                "title": "Correlation Matrix"
            })

        # Scatter Plots
        if len(numeric_columns) >= 2:

            for i in range(len(numeric_columns)):

                for j in range(i + 1, len(numeric_columns)):

                    visualizations.append({
                        "type": "scatter",
                        "x": numeric_columns[i],
                        "y": numeric_columns[j],
                        "title": f"{numeric_columns[i]} vs {numeric_columns[j]}"
                    })

        return {
            "recommended_visualizations": visualizations
        }