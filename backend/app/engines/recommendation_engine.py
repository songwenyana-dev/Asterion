class RecommendationEngine:
    """
    Generates business and analytics recommendations
    based on a dataset profile.
    """

    def recommend(self, profile: dict) -> dict:

        recommendations = []
        suggested_models = []
        suggested_visualizations = []

        numeric = len(profile["numeric_columns"])
        categorical = len(profile["categorical_columns"])

        # Machine Learning Recommendations
        if numeric >= 2:
            suggested_models.append("Regression")

        if categorical >= 1 and numeric >= 1:
            suggested_models.append("Classification")

        if numeric >= 2:
            suggested_models.append("Clustering")

        # Visualization Recommendations
        if numeric >= 1:
            suggested_visualizations.extend([
                "Histogram",
                "Box Plot"
            ])

        if numeric >= 2:
            suggested_visualizations.extend([
                "Correlation Heatmap",
                "Scatter Plot"
            ])

        if categorical >= 1:
            suggested_visualizations.extend([
                "Bar Chart",
                "Pie Chart"
            ])

        # Business Recommendations
        if profile["missing_values"] > 0:
            recommendations.append(
                "Clean missing values before performing advanced analytics."
            )

        if profile["duplicate_rows"] > 0:
            recommendations.append(
                "Remove duplicate records to improve data quality."
            )

        if numeric >= 2:
            recommendations.append(
                "Run correlation analysis to identify relationships between variables."
            )

        if numeric >= 1:
            recommendations.append(
                "Dataset is suitable for predictive machine learning."
            )

        if categorical >= 1:
            recommendations.append(
                "Perform segmentation analysis on categorical variables."
            )

        return {
            "recommended_models": suggested_models,
            "recommended_visualizations": suggested_visualizations,
            "business_recommendations": recommendations
        }