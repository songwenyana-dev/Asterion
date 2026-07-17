class DashboardEngine:
    """
    Builds the complete dashboard returned to the frontend.
    """

    def build(
        self,
        dataset_id: str,
        filename: str,
        profile: dict,
        executive_summary: dict,
        discoveries: dict,
        insights: dict,
        visualizations: dict,
        report: dict,
    ) -> dict:

        dashboard = {
            "dataset": {
                "dataset_id": dataset_id,
                "filename": filename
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

                "duplicates":
                    profile["duplicate_rows"]
            },

            "executive_summary":
                executive_summary,

            "discoveries":
                discoveries,

            "insights":
                insights,

            "visualizations":
                visualizations,

            "report":
                report
        }

        return dashboard