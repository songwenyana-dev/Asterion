from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.engines.orchestrator import AsterionOrchestrator
from app.services.dataset_reader import DatasetReader
from app.services.dataset_service import DatasetService
from app.services.upload_service import UploadService
from app.storage.dataset_storage import DatasetStorage

# Reasoning subsystem
from app.intelligence.translators.reasoning_orchestrator import ReasoningOrchestrator
from app.intelligence.translators.optimization_reasoning_builder import OptimizationReasoningBuilder
from app.intelligence.translators.forecasting_reasoning_builder import ForecastingReasoningBuilder
from app.intelligence.translators.statistics_reasoning_builder import StatisticsReasoningBuilder
from app.intelligence.translators.discovery_reasoning_builder import DiscoveryReasoningBuilder
from app.intelligence.translators.intelligence_reasoning_builder import IntelligenceReasoningBuilder

# Report builder
from app.intelligence.builder.deterministic_intelligence_report_builder import (
    DeterministicIntelligenceReportBuilder,
)
from app.intelligence.generation.deterministic_executive_summary_generator import (
    DeterministicExecutiveSummaryGenerator,
)
from app.intelligence.selection.executive_summary_selection_policy import (
    ExecutiveSummarySelectionPolicy,
)
from app.intelligence.validation.default_traceability_validator import (
    DefaultTraceabilityValidator,
)
from app.intelligence.identity.uuid4_report_id_generator import (
    Uuid4ReportIdGenerator,
)

# Schemas & Mappers
from app.schemas.intelligence import UploadResponse
from app.mappers.intelligence_mapper import to_intelligence_schema

router = APIRouter(
    prefix="/upload",
    tags=["Upload"]
)

# ---------------------------------------------------------------------------
# Services (constructed once at module scope)
# ---------------------------------------------------------------------------

upload_service = UploadService()
dataset_reader = DatasetReader()
dataset_storage = DatasetStorage()
dataset_service = DatasetService()
orchestrator = AsterionOrchestrator()

reasoning_orchestrator = ReasoningOrchestrator(
    optimization_builder=OptimizationReasoningBuilder(),
    forecasting_builder=ForecastingReasoningBuilder(),
    statistics_builder=StatisticsReasoningBuilder(),
    discovery_builder=DiscoveryReasoningBuilder(),
    intelligence_builder=IntelligenceReasoningBuilder(),
)

report_builder = DeterministicIntelligenceReportBuilder(
    summary_generator=DeterministicExecutiveSummaryGenerator(
        selection_policy=ExecutiveSummarySelectionPolicy(),
    ),
    traceability_validator=DefaultTraceabilityValidator(),
    id_generator=Uuid4ReportIdGenerator(),
)


# ---------------------------------------------------------------------------
# Endpoint
# ---------------------------------------------------------------------------

@router.post("/", response_model=UploadResponse)
async def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Upload a dataset and generate the complete Asterion intelligence."""

    if not await upload_service.validate_upload(file):
        raise HTTPException(
            status_code=400,
            detail="Only CSV and Excel files under 100MB are supported."
        )

    try:
        storage = await dataset_storage.save(file)
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    try:
        dataframe = await dataset_reader.read(file)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to read dataset: {exc}"
        )

    result = orchestrator.process(
        dataframe=dataframe,
        dataset_id=storage["dataset_id"],
        filename=file.filename,
    )

    # Build reasoning trace
    execution = result.analysis_execution
    trace = reasoning_orchestrator.build(
        optimization_output=execution.optimization,
        forecasting_output=execution.forecasting,
        statistics_output=execution.statistics,
        discovery_output=execution.discovery,
        intelligence_output=execution.intelligence,
        trace_id=storage["dataset_id"],
    )

    # Build intelligence report
    report = report_builder.build(trace)

    # Register dataset
    dataset_service.create_dataset(
        db=db,
        dataset_id=storage["dataset_id"],
        original_filename=file.filename,
        stored_filename=storage["filename"],
        file_path=storage["path"],
        rows=result.dashboard["overview"]["rows"],
        columns=result.dashboard["overview"]["columns"],
    )

    # Map and return
    return UploadResponse(
        dashboard=result.dashboard,
        intelligence=to_intelligence_schema(trace=trace, report=report),
    )
