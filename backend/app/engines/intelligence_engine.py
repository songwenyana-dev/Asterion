class IntelligenceEngine:
    """
    Transforms technical dataset statistics into executive-level insights.
    """

    def generate_report(self, profile: dict) -> dict:
        """
        Generate an executive intelligence report from a dataset profile.
        """

        rows = profile["rows"]
        columns = profile["columns"]
        missing_values = profile["missing_values"]
        duplicate_rows = profile["duplicate_rows"]

        total_cells = rows * columns

        if total_cells == 0:
            completeness = 0.0
        else:
            completeness = round(
                ((total_cells - missing_values) / total_cells) * 100,
                2
            )

        health_score = max(
            0,
            round(
                100
                - (missing_values * 2)
                - (duplicate_rows * 5)
            )
        )

        if health_score >= 90:
            assessment = "Excellent"

        elif health_score >= 75:
            assessment = "Good"

        elif health_score >= 60:
            assessment = "Fair"

        else:
            assessment = "Poor"

        recommendations = []

        if missing_values > 0:
            recommendations.append(
                "Investigate and handle missing values before modelling."
            )

        if duplicate_rows > 0:
            recommendations.append(
                "Remove duplicate records to improve data quality."
            )

        if len(profile["numeric_columns"]) >= 2:
            recommendations.append(
                "Dataset is suitable for correlation analysis."
            )

        if len(profile["numeric_columns"]) >= 1:
            recommendations.append(
                "Dataset is suitable for machine learning."
            )

        if len(recommendations) == 0:
            recommendations.append(
                "Dataset appears ready for advanced analytics."
            )

        return {
            "dataset_health_score": health_score,
            "overall_assessment": assessment,
            "completeness_percent": completeness,
            "ready_for_machine_learning": (
                len(profile["numeric_columns"]) > 0
            ),
            "recommendations": recommendations,
        }