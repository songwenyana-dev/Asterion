import { useState } from "react";

// ---------------------------------------------------------------------------
// Types — exact shape from the API
// ---------------------------------------------------------------------------

interface Evidence {
    source: string;
    kind: string;
    summary: string;
    reference: string | null;
    confidence: number | null;
}

interface ReasoningStep {
    id: string;
    stage: string;
    type: string;
    producer: string;
    title: string;
    message: string;
    confidence: number;
    evidence: Evidence[];
    depends_on: string[];
}

interface IntelligenceReport {
    id: string;
    summary: string;
    step_count: number;
}

interface Props {
    report: IntelligenceReport | null;
    trace: {
        id: string;
        steps: ReasoningStep[];
    };
    overview?: {
        rows: number;
        columns: number;
    };
}

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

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

// ---------------------------------------------------------------------------
// Component
// ---------------------------------------------------------------------------

export default function ExecutiveDecisionBrief({ report, trace, overview }: Props) {
    const [expandedRec, setExpandedRec] = useState<string | null>(null);

    if (!trace || !trace.steps || trace.steps.length === 0) {
        return (
            <div style={{
                background: "linear-gradient(135deg, #1a2332 0%, #1e293b 100%)",
                border: "1px solid rgba(51, 65, 85, 0.4)",
                borderRadius: "16px",
                padding: "48px",
                textAlign: "center",
                marginBottom: "24px",
            }}>
                <p style={{ color: "#64748b", fontSize: "0.95rem", margin: 0 }}>
                    Upload a dataset to generate an Executive Decision Brief.
                </p>
            </div>
        );
    }

    const recommendations = trace.steps.filter((s) => s.type === "recommendation");
    const warnings = trace.steps.filter((s) => s.type === "warning");
    const observations = trace.steps.filter((s) => s.type === "observation");
    const inferences = trace.steps.filter((s) => s.type === "inference");

    const primaryFinding = recommendations[0] || inferences[0] || observations[0];

    const confidentSteps = trace.steps.filter((s) => s.confidence > 0);
    const aggregateConfidence = confidentSteps.length > 0
        ? confidentSteps.reduce((sum, s) => sum + s.confidence, 0) / confidentSteps.length
        : 0;

    const totalEvidence = trace.steps.reduce((sum, s) => sum + s.evidence.length, 0);

    return (
        <div style={{
            background: "linear-gradient(135deg, #0f172a 0%, #1a2332 100%)",
            border: "1px solid rgba(59, 130, 246, 0.25)",
            borderRadius: "20px",
            overflow: "hidden",
            marginBottom: "24px",
        }}>
            {/* ── Header ─────────────────────────────────────────── */}
            <div style={{
                background: "linear-gradient(135deg, rgba(59, 130, 246, 0.12), rgba(139, 92, 246, 0.08))",
                borderBottom: "1px solid rgba(59, 130, 246, 0.15)",
                padding: "28px 32px",
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                flexWrap: "wrap",
                gap: "16px",
            }}>
                <div style={{ maxWidth: "560px" }}>
                    <p style={{
                        fontSize: "0.7rem",
                        fontWeight: 600,
                        color: "#64748b",
                        textTransform: "uppercase",
                        letterSpacing: "0.08em",
                        margin: "0 0 4px 0",
                    }}>
                        Executive Decision Brief
                    </p>
                    <h2 style={{
                        fontSize: "1.5rem",
                        fontWeight: 700,
                        color: "#f1f5f9",
                        margin: "0 0 6px 0",
                        letterSpacing: "-0.02em",
                        lineHeight: 1.25,
                    }}>
                        {primaryFinding?.title || "Analysis Complete"}
                    </h2>
                    {report?.summary && (
                        <p style={{ color: "#94a3b8", fontSize: "0.82rem", margin: 0, lineHeight: 1.5 }}>
                            {report.summary}
                        </p>
                    )}
                </div>

                {/* Confidence Ring — label only, no number */}
                <div style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "12px",
                    background: "rgba(15, 23, 42, 0.6)",
                    borderRadius: "14px",
                    padding: "12px 20px",
                }}>
                    <svg width="52" height="52" viewBox="0 0 52 52">
                        <circle cx="26" cy="26" r="22" fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="5" />
                        <circle
                            cx="26" cy="26" r="22"
                            fill="none"
                            stroke={confidenceColor(aggregateConfidence)}
                            strokeWidth="5"
                            strokeLinecap="round"
                            strokeDasharray={`${aggregateConfidence * 138.2} 138.2`}
                            transform="rotate(-90 26 26)"
                            style={{ transition: "stroke-dasharray 0.8s ease" }}
                        />
                        <text x="26" y="30" textAnchor="middle" fill={confidenceColor(aggregateConfidence)} fontSize="12" fontWeight={700}>
                            {confidenceLabel(aggregateConfidence)}
                        </text>
                    </svg>
                </div>
            </div>

            {/* ── Body Grid ─────────────────────────────────────── */}
            <div style={{ padding: "28px 32px", display: "grid", gridTemplateColumns: "1fr 1fr", gap: "20px" }}>
                {/* Business Situation */}
                <div style={{
                    background: "rgba(15, 23, 42, 0.5)",
                    border: "1px solid rgba(51, 65, 85, 0.3)",
                    borderRadius: "12px",
                    padding: "20px",
                }}>
                    <p style={{
                        fontSize: "0.65rem",
                        fontWeight: 600,
                        color: "#64748b",
                        textTransform: "uppercase",
                        letterSpacing: "0.06em",
                        margin: "0 0 10px 0",
                    }}>
                        Business Situation
                    </p>
                    {observations.length > 0 ? (
                        observations.slice(0, 3).map((obs, i) => (
                            <div key={obs.id} style={{
                                display: "flex",
                                alignItems: "flex-start",
                                gap: "8px",
                                marginBottom: i < 2 ? "8px" : 0,
                            }}>
                                <span style={{ color: "#3b82f6", fontSize: "0.7rem", marginTop: "1px" }}>●</span>
                                <p style={{ color: "#cbd5e1", fontSize: "0.82rem", margin: 0, lineHeight: 1.5 }}>
                                    {obs.title}
                                </p>
                            </div>
                        ))
                    ) : (
                        <p style={{ color: "#64748b", fontSize: "0.8rem", margin: 0 }}>
                            No structured observations available.
                        </p>
                    )}
                </div>

                {/* Primary Drivers */}
                <div style={{
                    background: "rgba(15, 23, 42, 0.5)",
                    border: "1px solid rgba(51, 65, 85, 0.3)",
                    borderRadius: "12px",
                    padding: "20px",
                }}>
                    <p style={{
                        fontSize: "0.65rem",
                        fontWeight: 600,
                        color: "#64748b",
                        textTransform: "uppercase",
                        letterSpacing: "0.06em",
                        margin: "0 0 10px 0",
                    }}>
                        Primary Drivers
                    </p>
                    {inferences.length > 0 ? (
                        inferences.slice(0, 3).map((inf, i) => (
                            <div key={inf.id} style={{
                                display: "flex",
                                alignItems: "flex-start",
                                gap: "8px",
                                marginBottom: i < 2 ? "8px" : 0,
                            }}>
                                <span style={{ color: "#8b5cf6", fontSize: "0.7rem", marginTop: "1px" }}>◆</span>
                                <div>
                                    <p style={{ color: "#cbd5e1", fontSize: "0.82rem", margin: "0 0 2px 0", lineHeight: 1.5 }}>
                                        {inf.title}
                                    </p>
                                    {inf.confidence > 0 && (
                                        <span style={{
                                            fontSize: "0.6rem",
                                            color: confidenceColor(inf.confidence),
                                            fontWeight: 600,
                                        }}>
                                            {confidenceLabel(inf.confidence)} confidence
                                        </span>
                                    )}
                                </div>
                            </div>
                        ))
                    ) : (
                        <p style={{ color: "#64748b", fontSize: "0.8rem", margin: 0 }}>
                            No causal drivers identified.
                        </p>
                    )}
                </div>
            </div>

            {/* ── Recommended Actions ────────────────────────────── */}
            {recommendations.length > 0 && (
                <div style={{ padding: "0 32px 28px" }}>
                    <p style={{
                        fontSize: "0.65rem",
                        fontWeight: 600,
                        color: "#64748b",
                        textTransform: "uppercase",
                        letterSpacing: "0.06em",
                        margin: "0 0 12px 0",
                    }}>
                        Recommended Actions
                    </p>
                    <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
                        {recommendations.slice(0, 3).map((rec) => {
                            const isExpanded = expandedRec === rec.id;
                            const stepEvidence = rec.evidence || [];
                            return (
                                <div key={rec.id}>
                                    <div
                                        style={{
                                            background: isExpanded
                                                ? "rgba(16, 185, 129, 0.08)"
                                                : "rgba(15, 23, 42, 0.5)",
                                            border: `1px solid ${isExpanded ? "rgba(16, 185, 129, 0.25)" : "rgba(51, 65, 85, 0.3)"}`,
                                            borderRadius: "10px",
                                            padding: "14px 18px",
                                            cursor: "pointer",
                                            transition: "all 0.15s ease",
                                        }}
                                        onClick={() => setExpandedRec(isExpanded ? null : rec.id)}
                                    >
                                        <div style={{
                                            display: "flex",
                                            justifyContent: "space-between",
                                            alignItems: "center",
                                            flexWrap: "wrap",
                                            gap: "8px",
                                        }}>
                                            <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
                                                <span style={{
                                                    background: "rgba(16, 185, 129, 0.2)",
                                                    color: "#10b981",
                                                    width: "22px",
                                                    height: "22px",
                                                    borderRadius: "6px",
                                                    display: "flex",
                                                    alignItems: "center",
                                                    justifyContent: "center",
                                                    fontSize: "0.7rem",
                                                    fontWeight: 700,
                                                }}>
                                                    {recommendations.indexOf(rec) + 1}
                                                </span>
                                                <span style={{ color: "#e2e8f0", fontSize: "0.88rem", fontWeight: 600 }}>
                                                    {rec.title}
                                                </span>
                                            </div>
                                            {rec.confidence > 0 && (
                                                <span style={{
                                                    fontSize: "0.65rem",
                                                    color: confidenceColor(rec.confidence),
                                                    fontWeight: 600,
                                                }}>
                                                    {confidenceLabel(rec.confidence)} confidence
                                                </span>
                                            )}
                                        </div>
                                    </div>

                                    {/* Expanded Evidence */}
                                    {isExpanded && (
                                        <div style={{
                                            background: "rgba(15, 23, 42, 0.8)",
                                            border: "1px solid rgba(51, 65, 85, 0.2)",
                                            borderTop: "none",
                                            borderRadius: "0 0 10px 10px",
                                            padding: "16px 18px",
                                            marginTop: "-1px",
                                        }}>
                                            {rec.message && rec.message !== rec.title && (
                                                <p style={{
                                                    color: "#94a3b8",
                                                    fontSize: "0.8rem",
                                                    margin: "0 0 12px 0",
                                                    lineHeight: 1.6,
                                                }}>
                                                    {rec.message}
                                                </p>
                                            )}
                                            {stepEvidence.length > 0 && (
                                                <div>
                                                    <p style={{
                                                        fontSize: "0.6rem",
                                                        fontWeight: 600,
                                                        color: "#64748b",
                                                        textTransform: "uppercase",
                                                        letterSpacing: "0.05em",
                                                        margin: "0 0 8px 0",
                                                    }}>
                                                        Supporting Evidence ({stepEvidence.length})
                                                    </p>
                                                    <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                                                        {stepEvidence.map((e, i) => (
                                                            <div key={i} style={{
                                                                display: "flex",
                                                                alignItems: "center",
                                                                gap: "8px",
                                                                fontSize: "0.72rem",
                                                                color: "#94a3b8",
                                                            }}>
                                                                <span style={{ color: "#3b82f6" }}>•</span>
                                                                <span>{e.summary}</span>
                                                                {e.confidence !== null && (
                                                                    <span style={{
                                                                        fontSize: "0.6rem",
                                                                        color: confidenceColor(e.confidence),
                                                                        fontWeight: 600,
                                                                    }}>
                                                                        {confidenceLabel(e.confidence)}
                                                                    </span>
                                                                )}
                                                            </div>
                                                        ))}
                                                    </div>
                                                </div>
                                            )}
                                        </div>
                                    )}
                                </div>
                            );
                        })}
                    </div>
                </div>
            )}

            {/* ── Risks ──────────────────────────────────────────── */}
            {warnings.length > 0 && (
                <div style={{ padding: "0 32px 28px" }}>
                    <p style={{
                        fontSize: "0.65rem",
                        fontWeight: 600,
                        color: "#64748b",
                        textTransform: "uppercase",
                        letterSpacing: "0.06em",
                        margin: "0 0 12px 0",
                    }}>
                        Risks & Considerations
                    </p>
                    <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                        {warnings.slice(0, 3).map((warn) => (
                            <div key={warn.id} style={{
                                background: "rgba(245, 158, 11, 0.06)",
                                border: "1px solid rgba(245, 158, 11, 0.12)",
                                borderRadius: "8px",
                                padding: "10px 14px",
                                display: "flex",
                                alignItems: "flex-start",
                                gap: "8px",
                            }}>
                                <span style={{ color: "#f59e0b", fontSize: "0.7rem", marginTop: "1px" }}>⚠</span>
                                <p style={{ color: "#fbbf24", fontSize: "0.82rem", margin: 0, lineHeight: 1.5 }}>
                                    {warn.title}
                                </p>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* ── Footer Bar ─────────────────────────────────────── */}
            <div style={{
                borderTop: "1px solid rgba(51, 65, 85, 0.2)",
                padding: "16px 32px",
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                flexWrap: "wrap",
                gap: "12px",
            }}>
                <div style={{ display: "flex", gap: "20px", flexWrap: "wrap" }}>
                    <div>
                        <span style={{ color: "#64748b", fontSize: "0.6rem", textTransform: "uppercase" }}>
                            Supporting Analyses
                        </span>
                        <p style={{ color: "#e2e8f0", fontSize: "0.85rem", fontWeight: 600, margin: "2px 0 0 0" }}>
                            {trace.steps.length} findings
                        </p>
                    </div>
                    <div>
                        <span style={{ color: "#64748b", fontSize: "0.6rem", textTransform: "uppercase" }}>
                            Evidence Sources
                        </span>
                        <p style={{ color: "#e2e8f0", fontSize: "0.85rem", fontWeight: 600, margin: "2px 0 0 0" }}>
                            {totalEvidence}
                        </p>
                    </div>
                    {overview && (
                        <div>
                            <span style={{ color: "#64748b", fontSize: "0.6rem", textTransform: "uppercase" }}>
                                Dataset
                            </span>
                            <p style={{ color: "#e2e8f0", fontSize: "0.85rem", fontWeight: 600, margin: "2px 0 0 0" }}>
                                {overview.rows.toLocaleString()} rows • {overview.columns} cols
                            </p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}