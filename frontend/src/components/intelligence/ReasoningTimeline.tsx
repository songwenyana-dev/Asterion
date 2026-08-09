import { useState } from "react";

interface Step {
    id: string;
    stage: string;
    type: string;
    producer: string;
    title: string;
    message: string;
    confidence: number;
    evidence: Array<{
        source: string;
        kind: string;
        summary: string;
        reference: string | null;
        confidence: number | null;
    }>;
    depends_on: string[];
}

interface Props {
    steps: Step[];
}

const STAGE_LABELS: Record<string, string> = {
    understanding: "Understanding",
    analysis: "Analysis",
    reasoning: "Reasoning",
    decision: "Decision",
    explanation: "Explanation",
};

const STAGE_COLORS: Record<string, string> = {
    understanding: "#3b82f6",
    analysis: "#8b5cf6",
    reasoning: "#6366f1",
    decision: "#10b981",
    explanation: "#6b7280",
};

function confidenceColor(c: number): string {
    if (c >= 0.85) return "#10b981";
    if (c >= 0.65) return "#f59e0b";
    return "#ef4444";
}

function confidenceLabel(c: number): string {
    if (c >= 0.85) return "High";
    if (c >= 0.65) return "Moderate";
    return "Limited";
}

function ConfidenceBadge({ confidence }: { confidence: number }) {
    if (confidence === 0 || confidence === null || confidence === undefined) {
        return (
            <span style={{
                background: "#1e293b",
                color: "#64748b",
                padding: "2px 10px",
                borderRadius: "12px",
                fontSize: "0.7rem",
                fontWeight: 600,
                whiteSpace: "nowrap",
            }}>
                N/A
            </span>
        );
    }
    const label = confidenceLabel(confidence);
    const color = confidenceColor(confidence);
    const bg = confidence >= 0.85 ? "#d1fae5" : confidence >= 0.65 ? "#fef3c7" : "#fee2e2";

    return (
        <span style={{
            background: bg,
            color: color,
            padding: "2px 10px",
            borderRadius: "12px",
            fontSize: "0.7rem",
            fontWeight: 600,
            whiteSpace: "nowrap",
            cursor: "help",
        }} title={
            confidence >= 0.85 ? "Strong evidential support from multiple analyses" :
            confidence >= 0.65 ? "Moderate support with some uncertainty" :
            "Limited evidence available"
        }>
            {label}
        </span>
    );
}

export default function ReasoningTimeline({ steps }: Props) {
    const [selectedStep, setSelectedStep] = useState<Step | null>(null);

    if (!steps || steps.length === 0) return null;

    return (
        <div style={{
            background: "linear-gradient(135deg, #1a2332 0%, #1e293b 100%)",
            border: "1px solid rgba(51, 65, 85, 0.4)",
            borderRadius: "16px",
            padding: "32px",
            marginBottom: "24px",
        }}>
            <div style={{ marginBottom: "24px" }}>
                <h2 style={{
                    fontSize: "1.3rem",
                    fontWeight: 700,
                    color: "#f1f5f9",
                    margin: "0 0 4px 0",
                }}>
                    Decision Intelligence
                </h2>
                <p style={{ color: "#64748b", fontSize: "0.8rem", margin: 0 }}>
                    How Asterion arrived at these conclusions
                </p>
            </div>

            {/* Narrative timeline */}
            <div style={{ position: "relative" }}>
                <div style={{
                    position: "absolute",
                    left: "15px",
                    top: "8px",
                    bottom: "8px",
                    width: "2px",
                    background: "linear-gradient(180deg, #3b82f6, #8b5cf6, #10b981, #f59e0b, #6b7280)",
                }} />

                <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
                    {steps.map((step, index) => {
                        const stageColor = STAGE_COLORS[step.stage] || "#6b7280";

                        return (
                            <div
                                key={step.id}
                                style={{
                                    position: "relative",
                                    paddingLeft: "40px",
                                    cursor: "pointer",
                                }}
                                onClick={() => setSelectedStep(step)}
                            >
                                <div style={{
                                    position: "absolute",
                                    left: "8px",
                                    top: "6px",
                                    width: "14px",
                                    height: "14px",
                                    borderRadius: "50%",
                                    background: stageColor,
                                    border: "2px solid rgba(255,255,255,0.1)",
                                    zIndex: 1,
                                }} />

                                <span style={{
                                    fontSize: "0.65rem",
                                    color: "#64748b",
                                    fontWeight: 600,
                                    display: "block",
                                    marginBottom: "2px",
                                }}>
                                    Step {index + 1}
                                </span>

                                <p style={{
                                    fontSize: "0.9rem",
                                    fontWeight: 600,
                                    color: "#e2e8f0",
                                    margin: "0 0 4px 0",
                                }}>
                                    {step.title}
                                </p>

                                {step.message !== step.title && (
                                    <p style={{
                                        fontSize: "0.8rem",
                                        color: "#94a3b8",
                                        margin: "0 0 6px 0",
                                        lineHeight: 1.5,
                                    }}>
                                        {step.message}
                                    </p>
                                )}

                                <div style={{
                                    display: "flex",
                                    alignItems: "center",
                                    gap: "12px",
                                }}>
                                    <span style={{
                                        fontSize: "0.65rem",
                                        color: stageColor,
                                        textTransform: "uppercase",
                                        fontWeight: 600,
                                    }}>
                                        {STAGE_LABELS[step.stage]}
                                    </span>
                                    <ConfidenceBadge confidence={step.confidence} />
                                    <button
                                        style={{
                                            background: "none",
                                            border: "none",
                                            color: "#60a5fa",
                                            cursor: "pointer",
                                            fontSize: "0.7rem",
                                            fontWeight: 600,
                                            padding: 0,
                                        }}
                                        onClick={(e) => {
                                            e.stopPropagation();
                                            setSelectedStep(step);
                                        }}
                                    >
                                        Evidence →
                                    </button>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>

            {/* Evidence Drawer */}
            {selectedStep && (
                <div style={{
                    position: "fixed",
                    inset: 0,
                    zIndex: 50,
                    display: "flex",
                    justifyContent: "flex-end",
                }}>
                    <div
                        style={{
                            position: "absolute",
                            inset: 0,
                            background: "rgba(0,0,0,0.5)",
                        }}
                        onClick={() => setSelectedStep(null)}
                    />
                    <div style={{
                        position: "relative",
                        width: "100%",
                        maxWidth: "450px",
                        background: "#1e293b",
                        height: "100%",
                        overflowY: "auto",
                        borderLeft: "1px solid #334155",
                    }}>
                        <div style={{
                            position: "sticky",
                            top: 0,
                            background: "#1e293b",
                            borderBottom: "1px solid #334155",
                            padding: "20px",
                            display: "flex",
                            justifyContent: "space-between",
                            alignItems: "center",
                        }}>
                            <h3 style={{ margin: 0 }}>Supporting Evidence</h3>
                            <button
                                onClick={() => setSelectedStep(null)}
                                style={{
                                    background: "none",
                                    border: "none",
                                    color: "#94a3b8",
                                    fontSize: "1.5rem",
                                    cursor: "pointer",
                                }}
                            >
                                ×
                            </button>
                        </div>

                        <div style={{ padding: "20px" }}>
                            {/* Recommendation / Finding */}
                            <div style={{ marginBottom: "24px" }}>
                                <p style={{
                                    color: "#94a3b8",
                                    fontSize: "0.7rem",
                                    textTransform: "uppercase",
                                    marginBottom: "6px",
                                    fontWeight: 600,
                                }}>
                                    Finding
                                </p>
                                <p style={{
                                    fontWeight: 600,
                                    fontSize: "0.95rem",
                                    color: "#f1f5f9",
                                    margin: 0,
                                    lineHeight: 1.5,
                                }}>
                                    {selectedStep.title}
                                </p>
                                {selectedStep.message && selectedStep.message !== selectedStep.title && (
                                    <p style={{
                                        color: "#94a3b8",
                                        fontSize: "0.85rem",
                                        marginTop: "8px",
                                        lineHeight: 1.6,
                                    }}>
                                        {selectedStep.message}
                                    </p>
                                )}
                            </div>

                            {/* Reason */}
                            <div style={{ marginBottom: "24px" }}>
                                <p style={{
                                    color: "#94a3b8",
                                    fontSize: "0.7rem",
                                    textTransform: "uppercase",
                                    marginBottom: "6px",
                                    fontWeight: 600,
                                }}>
                                    Reason
                                </p>
                                <p style={{
                                    color: "#cbd5e1",
                                    fontSize: "0.85rem",
                                    margin: 0,
                                    lineHeight: 1.5,
                                }}>
                                    {selectedStep.type === "recommendation"
                                        ? "Highest projected business impact among evaluated alternatives."
                                        : selectedStep.type === "warning"
                                            ? "Identified as a material risk during analysis."
                                            : selectedStep.type === "observation"
                                                ? "Directly observed in the dataset."
                                                : "Inferred from supporting analyses."}
                                </p>
                            </div>

                            {/* Confidence */}
                            <div style={{ marginBottom: "24px" }}>
                                <p style={{
                                    color: "#94a3b8",
                                    fontSize: "0.7rem",
                                    textTransform: "uppercase",
                                    marginBottom: "6px",
                                    fontWeight: 600,
                                }}>
                                    Confidence
                                </p>
                                <ConfidenceBadge confidence={selectedStep.confidence} />
                            </div>

                            {/* Evidence */}
                            {selectedStep.evidence && selectedStep.evidence.length > 0 && (
                                <div style={{ marginBottom: "24px" }}>
                                    <p style={{
                                        color: "#94a3b8",
                                        fontSize: "0.7rem",
                                        textTransform: "uppercase",
                                        marginBottom: "10px",
                                        fontWeight: 600,
                                    }}>
                                        Evidence ({selectedStep.evidence.length})
                                    </p>
                                    <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                                        {selectedStep.evidence.map((e, i) => (
                                            <div
                                                key={i}
                                                style={{
                                                    background: "#0f172a",
                                                    padding: "12px",
                                                    borderRadius: "8px",
                                                    border: "1px solid rgba(51, 65, 85, 0.3)",
                                                }}
                                            >
                                                <p style={{
                                                    fontSize: "0.85rem",
                                                    marginBottom: "6px",
                                                    color: "#e2e8f0",
                                                    lineHeight: 1.5,
                                                }}>
                                                    {e.summary}
                                                </p>
                                                <div style={{
                                                    display: "flex",
                                                    gap: "8px",
                                                    fontSize: "0.7rem",
                                                    color: "#64748b",
                                                    flexWrap: "wrap",
                                                }}>
                                                    <span>{e.source}</span>
                                                    <span>•</span>
                                                    <span style={{ textTransform: "capitalize" }}>
                                                        {e.kind.replace("_", " ")}
                                                    </span>
                                                    {e.confidence !== null && (
                                                        <>
                                                            <span>•</span>
                                                            <span style={{
                                                                color: confidenceColor(e.confidence),
                                                                fontWeight: 600,
                                                            }}>
                                                                {confidenceLabel(e.confidence)}
                                                            </span>
                                                        </>
                                                    )}
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {/* Assumptions */}
                            <div style={{ marginBottom: "24px" }}>
                                <p style={{
                                    color: "#94a3b8",
                                    fontSize: "0.7rem",
                                    textTransform: "uppercase",
                                    marginBottom: "6px",
                                    fontWeight: 600,
                                }}>
                                    Assumptions
                                </p>
                                <div style={{ display: "flex", flexDirection: "column", gap: "4px" }}>
                                    <p style={{ color: "#64748b", fontSize: "0.8rem", margin: 0 }}>
                                        • Historical relationships remain valid
                                    </p>
                                    <p style={{ color: "#64748b", fontSize: "0.8rem", margin: 0 }}>
                                        • Data quality is consistent
                                    </p>
                                    <p style={{ color: "#64748b", fontSize: "0.8rem", margin: 0 }}>
                                        • No external market disruption
                                    </p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}