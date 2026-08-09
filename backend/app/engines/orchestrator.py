from app.engines.analytics_engine import AnalyticsEngine
from app.engines.dashboard_engine import DashboardEngine
from app.engines.discovery_engine import DiscoveryEngine
from app.engines.insight_engine import InsightEngine
from app.engines.intelligence_engine import IntelligenceEngine
from app.engines.predictive_engine import PredictiveEngine
from app.engines.recommendation_engine import RecommendationEngine
from app.engines.report_engine import ReportEngine
from app.engines.statistical_engine import StatisticalEngine
from app.engines.visualization_engine import VisualizationEngine

from app.services.dataset_profiler import DatasetProfiler

from app.engines.forecasting_engine import ForecastingEngine

from app.engines.optimization import OptimizationEngine

from app.value_objects.analysis_execution import AnalysisExecution
from app.value_objects.orchestration_result import OrchestrationResult


class AsterionOrchestrator:
    """
    Central Intelligence Coordinator
    """

    def __init__(self):

        self.profiler = DatasetProfiler()

        self.statistical_engine = StatisticalEngine()

        self.intelligence_engine = IntelligenceEngine()

        self.analytics_engine = AnalyticsEngine()

        self.predictive_engine = PredictiveEngine()

        self.discovery_engine = DiscoveryEngine()

        self.insight_engine = InsightEngine()

        self.visualization_engine = VisualizationEngine()

        self.recommendation_engine = RecommendationEngine()

        self.report_engine = ReportEngine()

        self.dashboard_engine = DashboardEngine()

        self.forecasting_engine = ForecastingEngine()

        self.optimization_engine = OptimizationEngine()

    def process(
        self,
        dataframe,
        dataset_id: str,
        filename: str
    ):

        profile = self.profiler.profile(
            dataframe
        )

        statistics = self.statistical_engine.generate(
            dataframe
        )

        executive_summary = self.intelligence_engine.generate_report(
            profile
        )

        analytics = self.analytics_engine.analyze(
            dataframe
        )

        forecasting = self.forecasting_engine.forecast(
            dataframe
        )

        optimization = self.optimization_engine.optimize(
            dataframe
        )

        print("================ OPTIMIZATION DEBUG ================")
        print(optimization)
        print("====================================================")

        predictive = self.predictive_engine.predict(
            dataframe
        )

        discoveries = self.discovery_engine.discover(
            dataframe
        )

        insights = self.insight_engine.generate(
            dataframe,
            profile,
            discoveries
        )

        visualizations = self.visualization_engine.generate(
            dataframe
        )

        recommendations = self.recommendation_engine.recommend(
            profile,
            discoveries
        )

        report = self.report_engine.generate(
            profile=profile,
            executive_summary=executive_summary,
            analytics=analytics,
            recommendations=recommendations
        )

        # ------------------------------------------------------------------
        # Build AnalysisExecution from raw engine outputs
        # ------------------------------------------------------------------

        execution = AnalysisExecution(
            optimization=optimization,
            forecasting=forecasting,
            statistics=statistics,
            discovery=discoveries,
            intelligence=executive_summary,
        )

        # ------------------------------------------------------------------
        # Build dashboard
        # ------------------------------------------------------------------

        dashboard = self.dashboard_engine.build(
            dataset_id=dataset_id,
            filename=filename,
            profile=profile,
            executive_summary=executive_summary,
            discoveries=discoveries,
            insights=insights,
            recommendations=recommendations,
            visualizations=visualizations,
            statistics=statistics,
            analytics=analytics,
            predictive=predictive,
            report=report,
            forecasting=forecasting,
            optimization=optimization,
        )

        # ------------------------------------------------------------------
        # Return canonical result
        # ------------------------------------------------------------------

        return OrchestrationResult(
            analysis_execution=execution,
            dashboard=dashboard,
        )