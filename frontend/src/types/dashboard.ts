export interface DatasetSchema {
    dataset_id: string;
    filename: string;
}

export interface OverviewSchema {
    health_score: number;
    assessment: string;
    rows: number;
    columns: number;
    missing_values: number;
    duplicate_rows: number;
    memory_usage_kb: number;
    numeric_columns: string[];
    categorical_columns: string[];
    completeness_percent: number;
}

export interface EvidenceSchema {
    evidence_type: string;
    description: string;
    source: string;
    value: unknown;
    confidence: number;
    is_heuristic: boolean;
}

export interface ReasoningChainSchema {
    observation: string;
    evidence: EvidenceSchema[];
    interpretation: string;
    implication: string;
    recommendation: string;
    confidence: number;
    is_causal: boolean;
    limitations: string[];
}

export interface NumericColumnStats {
    count: number;
    mean: number;
    median: number;
    minimum: number;
    maximum: number;
    variance: number;
    standard_deviation: number;
    outlier_count: number;
}

export interface CategoricalColumnStats {
    count: number;
    unique_values: number;
    most_common: string;
    cardinality: number;
}

export interface StatisticsSchema {
    numeric_columns: Record<string, NumericColumnStats>;
    categorical_columns: Record<string, CategoricalColumnStats>;
}

export interface QualityMetrics {
    rows: number;
    columns: number;
    numeric_columns: number;
    categorical_columns: number;
    missing_values: number;
    duplicate_rows: number;
}

export interface CorrelationItem {
    column_1: string;
    column_2: string;
    correlation: number;
}

export interface AnalyticsSchema {
    quality_metrics: QualityMetrics;
    strongest_correlations: CorrelationItem[];
    correlation_matrix: Record<string, Record<string, number>>;
    missing_patterns: Record<string, { missing: number; percentage: number }>;
    outliers: Record<string, number>;
    machine_learning_readiness: {
        ready: boolean;
        numeric_features: number;
        potential_targets: string[];
    };
    descriptive_statistics: Record<string, NumericColumnStats>;
}

export interface PredictiveSchema {
    available: boolean;
    target?: string;
    problem_type?: string;
    model?: string;
    metrics: Record<string, unknown>;
    top_features: Array<{ feature: string; importance: number }>;
    target_confidence: number;
    target_reasoning: string[];
    target_rankings: Array<{ column: string; score: number; reasons: string[] }>;
}

export interface ForecastItem {
    period: number;
    prediction: number;
    lower_bound: number;
    upper_bound: number;
}

export interface ForecastingSchema {
    available: boolean;
    method?: string;
    target?: string;
    reason?: string;
    forecast: ForecastItem[];
    forecast_periods: number;
    forecast_rmse?: number;
    target_confidence: number;
    business_summary?: string;
    selection_reasons: string[];
    historical_observations: number;
}

export interface OptimizationReadiness {
    ready: boolean;
    score: number;
    reasons: string[];
    summary: string;
}

export interface OptimizationSolution {
    success: boolean;
    status: string;
    objective_value: number | null;
    decision_variables: Record<string, number>;
    slack: unknown[];
    message: string;
    feasible?: boolean;
    constraints_satisfied?: boolean;
    readiness_score?: number;
    readiness_reasons?: string[];
}

export interface OptimizationSchema {
    objective: {
        objective: string | null;
        direction: string | null;
        confidence: number;
        reason: string;
        ranking: Array<{ column: string; score: number; reasons: string[] }>;
    };
    variables: {
        count: number;
        variables: Array<{
            name: string;
            lower_bound: number;
            upper_bound: number;
        }>;
    };
    constraints: {
        count: number;
        constraints: unknown[];
        excluded_constraints: unknown[];
    };
    model: {
        optimization_type: string;
        solver: string;
        model_ready: boolean;
    };
    readiness: OptimizationReadiness;
    solution: OptimizationSolution;
    recommendations: Array<{ title: string; description: string }>;
    executive_summary: {
        business_summary: string;
        expected_impact: string;
    };
}

export interface DiscoveriesSchema {
    potential_primary_keys: string[];
    datetime_columns: string[];
    high_cardinality_columns: string[];
    constant_columns: string[];
    categorical_columns: string[];
    numeric_columns: string[];
    binary_columns: string[];
    target_candidates: string[];
    identifier_columns: string[];
    percentage_missing: Record<string, number>;
}

export interface InsightsSchema {
    insights: string[];
}

export interface RecommendationsSchema {
    business_recommendations: string[];
    next_actions: string[];
}

export interface VisualizationSchema {
    histograms: string[];
    boxplots: string[];
    bar_charts: string[];
    scatter_plots: Array<{ x: string; y: string }>;
    correlation_heatmap: { columns: string[] } | null;
}

export interface ReportSchema {
    title: string;
    overview: {
        rows: number;
        columns: number;
        dataset_health_score: number;
        overall_assessment: string;
        machine_learning_ready: boolean;
    };
    data_quality: {
        missing_values: number;
        duplicate_rows: number;
        completeness_percent: number;
    };
    dataset_structure: {
        numeric_columns: string[];
        categorical_columns: string[];
        data_types: Record<string, string>;
    };
    analytics: AnalyticsSchema;
    reasoning_chains: ReasoningChainSchema[];
    recommendations: RecommendationsSchema;
}

export interface ExecutiveSummarySchema {
    dataset_health_score: number;
    overall_assessment: string;
    completeness_percent: number;
    ready_for_machine_learning: boolean;
    key_findings: Array<{
        observation: string;
        confidence: number;
        is_causal: boolean;
        is_heuristic: boolean;
    }>;
    capabilities_available: string[];
    reasoning_count: number;
    recommendations: string[];
}

export interface StageResult {
    success: boolean;
    result: unknown;
}

export interface ExecutionContextSchema {
    dataset_id: string;
    filename: string;
    started_at: string;
    duration_ms: number;
    success: boolean;
    error: string | null;
    stages: Record<string, StageResult>;
}

export interface DashboardSchema {
    dataset: DatasetSchema;
    overview: OverviewSchema;
    statistics: StatisticsSchema;
    analytics: AnalyticsSchema;
    predictive: PredictiveSchema;
    forecasting: ForecastingSchema;
    optimization: OptimizationSchema;
    executive_summary: ExecutiveSummarySchema;
    discoveries: DiscoveriesSchema;
    insights: InsightsSchema;
    recommendations: RecommendationsSchema;
    visualizations: VisualizationSchema;
    report: ReportSchema;
    reasoning_chains: ReasoningChainSchema[];
    evidence_registry: EvidenceSchema[];
    execution_context: ExecutionContextSchema;
}
