import time

from app.engines.analytics_engine import AnalyticsEngine
from app.engines.dashboard_engine import DashboardEngine
from app.engines.discovery_engine import DiscoveryEngine
from app.engines.forecasting_engine import ForecastingEngine
from app.engines.insight_engine import InsightEngine
from app.engines.predictive_engine import PredictiveEngine
from app.engines.recommendation_engine import RecommendationEngine
from app.engines.statistical_engine import StatisticalEngine
from app.engines.visualization_engine import VisualizationEngine

from app.intelligence.execution_context import ExecutionContext
from app.intelligence.intelligence_service import IntelligenceService

from app.services.dataset_profiler import DatasetProfiler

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

        self.analytics_engine = AnalyticsEngine()

        self.predictive_engine = PredictiveEngine()

        self.discovery_engine = DiscoveryEngine()

        self.insight_engine = InsightEngine()

        self.visualization_engine = VisualizationEngine()

        self.recommendation_engine = RecommendationEngine()

        self.forecasting_engine = ForecastingEngine()

        self.optimization_engine = OptimizationEngine()

        self.intelligence_service = IntelligenceService()

        self.dashboard_engine = DashboardEngine()

    def process(
        self,
        dataframe,
        dataset_id: str,
        filename: str
    ):
        started_at = time.perf_counter()

        context = ExecutionContext(
            dataset_id=dataset_id,
            filename=filename,
        )

        try:
            profile = self.profiler.profile(
                dataframe
            )
            context = context.with_stage("profiling", profile)

            statistics = self.statistical_engine.generate(
                dataframe
            )
            context = context.with_stage("statistics", statistics)

            analytics = self.analytics_engine.analyze(
                dataframe
            )
            context = context.with_stage("analytics", analytics)

            forecasting = self.forecasting_engine.forecast(
                dataframe
            )
            context = context.with_stage("forecasting", forecasting)

            optimization = self.optimization_engine.optimize(
                dataframe
            )
            context = context.with_stage("optimization", optimization)

            predictive = self.predictive_engine.predict(
                dataframe
            )
            context = context.with_stage("predictive", predictive)

            discoveries = self.discovery_engine.discover(
                dataframe
            )
            context = context.with_stage("discovery", discoveries)

            insights = self.insight_engine.generate(
                dataframe,
                profile,
                discoveries
            )
            context = context.with_stage("insights", insights)

            visualizations = self.visualization_engine.generate(
                dataframe
            )
            context = context.with_stage("visualizations", visualizations)

            recommendations = self.recommendation_engine.recommend(
                profile,
                discoveries
            )
            context = context.with_stage("recommendations", recommendations)

            intelligence = self.intelligence_service.synthesize(
                dataframe=dataframe,
                profile=profile,
                statistics=statistics,
                analytics=analytics,
                discoveries=discoveries,
                predictive=predictive,
                forecasting=forecasting,
                optimization=optimization,
            )
            context = context.with_stage("intelligence", intelligence)

            dashboard = self.dashboard_engine.build(
                dataset_id=dataset_id,
                filename=filename,
                profile=profile,
                executive_summary=intelligence["executive_summary"],
                discoveries=discoveries,
                insights=insights,
                recommendations=recommendations,
                visualizations=visualizations,
                statistics=statistics,
                analytics=analytics,
                predictive=predictive,
                report=intelligence["report"],
                forecasting=forecasting,
                optimization=optimization,
            )

            dashboard["reasoning_chains"] = intelligence.get("reasoning_chains", [])
            dashboard["evidence_registry"] = intelligence.get("evidence_registry", [])

            duration_ms = (time.perf_counter() - started_at) * 1000
            context = ExecutionContext(
                dataset_id=context.dataset_id,
                filename=context.filename,
                started_at=context.started_at,
                duration_ms=duration_ms,
                success=True,
                stages=context.stages,
            )

            dashboard["execution_context"] = context.to_dict()

            execution = AnalysisExecution(
                optimization=optimization,
                forecasting=forecasting,
                statistics=statistics,
                discovery=discoveries,
                intelligence=intelligence,
            )

            return OrchestrationResult(
                analysis_execution=execution,
                dashboard=dashboard,
            )

        except Exception as exc:
            duration_ms = (time.perf_counter() - started_at) * 1000
            context = ExecutionContext(
                dataset_id=dataset_id,
                filename=filename,
                started_at=context.started_at,
                duration_ms=duration_ms,
                success=False,
                error=str(exc),
                stages=context.stages,
            )
            raise
