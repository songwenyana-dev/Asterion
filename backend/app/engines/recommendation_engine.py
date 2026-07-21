class RecommendationEngine:
    """
    Generates actionable business, analytics and machine learning
    recommendations from a dataset profile.
    """

    def recommend(self, profile: dict, discoveries: dict) -> dict:

        recommendations = []
        suggested_models = []
        suggested_visualizations = []
        next_actions = []

        numeric = len(profile["numeric_columns"])
        categorical = len(profile["categorical_columns"])

        # ---------- Machine Learning ----------

        if discoveries["target_candidates"]:
            suggested_models.extend([
                "Regression",
                "Classification"
            ])

        if numeric >= 2:
            suggested_models.append("Clustering")

        # ---------- Visualizations ----------

        if numeric:
            suggested_visualizations.extend([
                "Histogram",
                "Box Plot",
                "Distribution Plot"
            ])

        if numeric >= 2:
            suggested_visualizations.extend([
                "Correlation Heatmap",
                "Scatter Plot"
            ])

        if categorical:
            suggested_visualizations.extend([
                "Bar Chart",
                "Pie Chart"
            ])

        # ---------- Data Quality ----------

        if profile["missing_values"] > 0:
            recommendations.append(
                "Impute or remove missing values before predictive modelling."
            )

        if profile["duplicate_rows"] > 0:
            recommendations.append(
                "Remove duplicate records to improve data quality."
            )

        if discoveries["constant_columns"]:
            recommendations.append(
                "Remove constant columns because they carry no predictive value."
            )

        if discoveries["identifier_columns"]:
            recommendations.append(
                "Exclude identifier columns from machine learning models."
            )

        if discoveries["high_cardinality_columns"]:
            recommendations.append(
                "Review high-cardinality columns before encoding."
            )

        # ---------- Business ----------

        if numeric >= 2:
            recommendations.append(
                "Perform correlation and feature importance analysis."
            )

        if categorical:
            recommendations.append(
                "Explore customer or operational segmentation."
            )

        if discoveries["target_candidates"]:
            recommendations.append(
                "Dataset appears suitable for supervised machine learning."
            )

        # ---------- Next Actions ----------

        next_actions.extend([
            "Explore interactive visualizations.",
            "Generate executive report.",
            "Build predictive model.",
            "Run optimization analysis."
        ])

        return {
            "recommended_models": sorted(set(suggested_models)),
            "recommended_visualizations": sorted(set(suggested_visualizations)),
            "business_recommendations": recommendations,
            "next_actions": next_actions
        }