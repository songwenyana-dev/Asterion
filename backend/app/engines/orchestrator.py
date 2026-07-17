from app.engines.analytics_engine import AnalyticsEngine
from app.engines.dashboard_engine import DashboardEngine
from app.engines.discovery_engine import DiscoveryEngine
from app.engines.insight_engine import InsightEngine
from app.engines.intelligence_engine import IntelligenceEngine
from app.engines.recommendation_engine import RecommendationEngine
from app.engines.report_engine import ReportEngine
from app.engines.visualization_engine import VisualizationEngine

from app.services.dataset_profiler import DatasetProfiler


class AsterionOrchestrator:
    """
    Coordinates every intelligence engine inside Asterion.
    """

    def __init__(self):

        self.profiler = DatasetProfiler()

        self.intelligence_engine = IntelligenceEngine()
        self.analytics_engine = AnalyticsEngine()
        self.discovery_engine = DiscoveryEngine()
        self.insight_engine = InsightEngine()
        self.visualization_engine = VisualizationEngine()
        self.recommendation_engine = RecommendationEngine()
        self.report_engine = ReportEngine()
        self.dashboard_engine = DashboardEngine()

    def process(
        self,
        dataframe,
        dataset_id: str,
        filename: str
    ):

        # Dataset Profile
        profile = self.profiler.profile(dataframe)

        # Executive Summary
        executive_summary = self.intelligence_engine.generate_report(
            profile
        )

        # Analytics
        analytics = self.analytics_engine.analyze(
            dataframe
        )

        # Discoveries
        discoveries = self.discovery_engine.discover(
            dataframe
        )

        # Insights
        insights = self.insight_engine.generate(
            dataframe,
            profile,
            discoveries
        )

        # Visualization Plan
        visualizations = self.visualization_engine.generate(
            dataframe
        )

        # Recommendations
        recommendations = self.recommendation_engine.recommend(
            profile
        )

        # Executive Report
        report = self.report_engine.generate(
            profile=profile,
            executive_summary=executive_summary,
            analytics=analytics,
            recommendations=recommendations,
        )

        # Dashboard
        dashboard = self.dashboard_engine.build(
            dataset_id=dataset_id,
            filename=filename,
            profile=profile,
            executive_summary=executive_summary,
            discoveries=discoveries,
            insights=insights,
            visualizations=visualizations,
            report=report,
        )

        return {
            "profile": profile,
            "dashboard": dashboard
        }