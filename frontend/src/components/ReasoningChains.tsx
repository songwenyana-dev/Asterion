import type { DashboardSchema } from "../types/dashboard";

type Props = {
    dashboard: DashboardSchema | null;
};

type ReasoningChain = {
    observation: string;
    evidence: Array<{
        evidence_type: string;
        description: string;
        source: string;
        confidence: number;
        is_heuristic: boolean;
    }>;
    interpretation: string;
    implication: string;
    recommendation: string;
    confidence: number;
    is_causal: boolean;
    limitations: string[];
};

function ReasoningChains({ dashboard }: Props) {

    const chains: ReasoningChain[] = dashboard?.reasoning_chains ?? [];

    if (chains.length === 0) {
        return null;
    }

    const getEvidenceTypeColor = (type: string): string => {
        switch (type) {
            case "dataset_column":
                return "#3b82f6";
            case "statistical_result":
                return "#10b981";
            case "correlation":
                return "#f59e0b";
            case "model_metric":
                return "#8b5cf6";
            case "feature_importance":
                return "#ec4899";
            case "forecast_value":
                return "#06b6d4";
            case "forecast_error":
                return "#ef4444";
            case "optimization_variable":
                return "#84cc16";
            case "optimization_constraint":
                return "#f97316";
            case "optimization_objective":
                return "#14b8a6";
            case "discovered_pattern":
                return "#a855f7";
            case "source_observation":
                return "#6b7280";
            case "business_rule":
                return "#6366f1";
            case "heuristic":
                return "#f43f5e";
            default:
                return "#6b7280";
        }
    };

    return (
        <div
            style={{
                background: "#1e293b",
                borderRadius: "14px",
                padding: "25px",
                marginBottom: "20px"
            }}
        >
            <h2>Evidence & Reasoning</h2>

            <p
                style={{
                    marginTop: "10px",
                    color: "#94a3b8",
                    fontSize: "0.95rem"
                }}
            >
                {chains.length} reasoning chain{chains.length !== 1 ? "s" : ""} generated from analysis
            </p>

            <div style={{ marginTop: "25px" }}>
                {chains.map((chain, index) => (
                    <div
                        key={index}
                        style={{
                            background: "#0f172a",
                            borderRadius: "12px",
                            padding: "20px",
                            marginBottom: "15px",
                            border: "1px solid #334155"
                        }}
                    >
                        {/* Confidence Badge */}
                        <div
                            style={{
                                display: "flex",
                                justifyContent: "space-between",
                                alignItems: "center",
                                marginBottom: "15px"
                            }}
                        >
                            <span
                                style={{
                                    background: "#334155",
                                    color: "#e2e8f0",
                                    padding: "4px 12px",
                                    borderRadius: "20px",
                                    fontSize: "0.8rem"
                                }}
                            >
                                Chain #{index + 1}
                            </span>

                            <div style={{ display: "flex", gap: "8px" }}>
                                {chain.is_causal && (
                                    <span
                                        style={{
                                            background: "#7c3aed33",
                                            color: "#a78bfa",
                                            padding: "4px 12px",
                                            borderRadius: "20px",
                                            fontSize: "0.8rem"
                                        }}
                                    >
                                        Causal Claim
                                    </span>
                                )}
                                <span
                                    style={{
                                        background: chain.confidence >= 0.7 ? "#05966933" : "#d9770633",
                                        color: chain.confidence >= 0.7 ? "#34d399" : "#fbbf24",
                                        padding: "4px 12px",
                                        borderRadius: "20px",
                                        fontSize: "0.8rem"
                                    }}
                                >
                                    {Math.round(chain.confidence * 100)}% confidence
                                </span>
                            </div>
                        </div>

                        {/* Observation */}
                        <div style={{ marginBottom: "15px" }}>
                            <h4
                                style={{
                                    color: "#60a5fa",
                                    marginBottom: "5px",
                                    fontSize: "0.9rem"
                                }}
                            >
                                Observation
                            </h4>
                            <p style={{ color: "#e2e8f0", lineHeight: "1.6" }}>
                                {chain.observation}
                            </p>
                        </div>

                        {/* Evidence */}
                        <div style={{ marginBottom: "15px" }}>
                            <h4
                                style={{
                                    color: "#94a3b8",
                                    marginBottom: "10px",
                                    fontSize: "0.9rem"
                                }}
                            >
                                Evidence ({chain.evidence.length} items)
                            </h4>
                            <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                                {chain.evidence.map((evidence, evidenceIndex) => (
                                    <div
                                        key={evidenceIndex}
                                        style={{
                                            background: "#1e293b",
                                            borderRadius: "8px",
                                            padding: "12px",
                                            border: "1px solid #334155"
                                        }}
                                    >
                                        <div
                                            style={{
                                                display: "flex",
                                                justifyContent: "space-between",
                                                alignItems: "center",
                                                marginBottom: "5px"
                                            }}
                                        >
                                            <span
                                                style={{
                                                    background: getEvidenceTypeColor(evidence.evidence_type),
                                                    color: "white",
                                                    padding: "2px 8px",
                                                    borderRadius: "4px",
                                                    fontSize: "0.75rem"
                                                }}
                                            >
                                                {evidence.evidence_type.replace(/_/g, " ")}
                                            </span>
                                            {evidence.is_heuristic && (
                                                <span
                                                    style={{
                                                        background: "#f43f5e33",
                                                        color: "#fda4af",
                                                        padding: "2px 8px",
                                                        borderRadius: "4px",
                                                        fontSize: "0.75rem"
                                                    }}
                                                >
                                                    Heuristic
                                                </span>
                                            )}
                                        </div>
                                        <p
                                            style={{
                                                color: "#cbd5e1",
                                                fontSize: "0.85rem",
                                                marginBottom: "4px"
                                            }}
                                        >
                                            {evidence.description}
                                        </p>
                                        <p
                                            style={{
                                                color: "#64748b",
                                                fontSize: "0.75rem"
                                            }}
                                        >
                                            Source: {evidence.source}
                                        </p>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* Interpretation */}
                        <div style={{ marginBottom: "15px" }}>
                            <h4
                                style={{
                                    color: "#94a3b8",
                                    marginBottom: "5px",
                                    fontSize: "0.9rem"
                                }}
                            >
                                Interpretation
                            </h4>
                            <p style={{ color: "#e2e8f0", lineHeight: "1.6" }}>
                                {chain.interpretation}
                            </p>
                        </div>

                        {/* Implication */}
                        <div style={{ marginBottom: "15px" }}>
                            <h4
                                style={{
                                    color: "#94a3b8",
                                    marginBottom: "5px",
                                    fontSize: "0.9rem"
                                }}
                            >
                                Implication
                            </h4>
                            <p style={{ color: "#e2e8f0", lineHeight: "1.6" }}>
                                {chain.implication}
                            </p>
                        </div>

                        {/* Recommendation */}
                        <div style={{ marginBottom: "15px" }}>
                            <h4
                                style={{
                                    color: "#34d399",
                                    marginBottom: "5px",
                                    fontSize: "0.9rem"
                                }}
                            >
                                Recommendation
                            </h4>
                            <p style={{ color: "#e2e8f0", lineHeight: "1.6" }}>
                                {chain.recommendation}
                            </p>
                        </div>

                        {/* Limitations */}
                        {chain.limitations.length > 0 && (
                            <div>
                                <h4
                                    style={{
                                        color: "#fbbf24",
                                        marginBottom: "5px",
                                        fontSize: "0.9rem"
                                    }}
                                >
                                    Limitations
                                </h4>
                                <ul style={{ color: "#cbd5e1", paddingLeft: "20px" }}>
                                    {chain.limitations.map((limitation, limitIndex) => (
                                        <li key={limitIndex} style={{ marginBottom: "4px" }}>
                                            {limitation}
                                        </li>
                                    ))}
                                </ul>
                            </div>
                        )}
                    </div>
                ))}
            </div>
        </div>
    );
}

export default ReasoningChains;
