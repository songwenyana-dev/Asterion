class DashboardEngine:
    """
    Builds the complete enterprise dashboard
    returned to the frontend.
    """

    def build(
        self,
        dataset_id: str,
        filename: str,
        profile: dict,
        executive_summary: dict,
        discoveries: dict,
        insights: dict,
        recommendations: dict,
        visualizations: dict,
        statistics: dict,
        analytics: dict,
        forecasting: dict,
        predictive: dict,
        optimization: dict,
        report: dict,
    ) -> dict:

        return {

            "dataset": {
                "dataset_id": dataset_id,
                "filename": filename,
            },

            "overview": {

                "health_score":
                    executive_summary["dataset_health_score"],

                "assessment":
                    executive_summary["overall_assessment"],

                "rows":
                    profile["rows"],

                "columns":
                    profile["columns"],

                "missing_values":
                    profile["missing_values"],

                "duplicate_rows":
                    profile["duplicate_rows"],

                "memory_usage_kb":
                    profile["memory_usage_kb"],

                "numeric_columns":
                    profile["numeric_columns"],

                "categorical_columns":
                    profile["categorical_columns"],

                "completeness_percent":
                    executive_summary.get("completeness_percent", 0.0),
            },

            "statistics":
                statistics,

            "analytics":
                analytics,

            "predictive":
                predictive,

            "forecasting":
                forecasting,

            "optimization":
                optimization,

            "executive_summary":
                executive_summary,

            "discoveries":
                discoveries,

            "insights":
                insights,

            "recommendations":
                recommendations,

            "visualizations":
                visualizations,

            "report":
                report,
        }