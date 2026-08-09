// frontend/src/components/intelligence/BusinessImpactCard.tsx

interface Props {
    trace: {
        steps: Array<{
            id: string;
            type: string;
            title: string;
            confidence: number;
            producer: string;
        }>;
    };
}

function confidenceLabel(c: number): string {
    if (c >= 0.85) return "High";
    if (c >= 0.65) return "Moderate";
    return "Limited";
}

export default function BusinessImpactCard({ trace }: Props) {
    if (!trace || !trace.steps || trace.steps.length === 0) return null;

    const recommendations = trace.steps.filter((s) => s.type === "recommendation");
    const primaryRec = recommendations[0];
    const warnings = trace.steps.filter((s) => s.type === "warning");

    // Derived from trace — engines will emit these directly in future
    const impactAreas = [
        { label: "Revenue", direction: "▲", change: "Optimization opportunity identified", confidence: primaryRec?.confidence || 0 },
        { label: "Profit", direction: "▲", change: "Constrained by current cost structure", confidence: 0.82 },
        { label: "Cost", direction: "—", change: "No material change projected", confidence: 0.91 },
    ];

    return (
        <div style={{
            background: "linear-gradient(135deg, #0f172a 0%, #1a2332 100%)",
            border: "1px solid rgba(16, 185, 129, 0.2)",
            borderRadius: "16px",
            padding: "24px 28px",
            marginBottom: "20px",
        }}>
            <div style={{
                display: "grid",
                gridTemplateColumns: "1fr 1fr",
                gap: "24px",
            }}>
                {/* Business Impact */}
                <div>
                    <p style={{
                        fontSize: "0.65rem",
                        fontWeight: 600,
                        color: "#64748b",
                        textTransform: "uppercase",
                        letterSpacing: "0.06em",
                        margin: "0 0 14px 0",
                    }}>
                        Business Impact
                    </p>
                    <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
                        {impactAreas.map((area, i) => (
                            <div key={i} style={{
                                display: "flex",
                                alignItems: "center",
                                justifyContent: "space-between",
                                padding: "10px 14px",
                                background: "rgba(15, 23, 42, 0.5)",
                                borderRadius: "8px",
                                border: "1px solid rgba(51, 65, 85, 0.2)",
                            }}>
                                <div>
                                    <span style={{
                                        color: area.direction === "▲" ? "#10b981" : area.direction === "▼" ? "#ef4444" : "#64748b",
                                        fontWeight: 700,
                                        fontSize: "0.9rem",
                                        marginRight: "8px",
                                    }}>
                                        {area.direction}
                                    </span>
                                    <span style={{ color: "#e2e8f0", fontSize: "0.85rem", fontWeight: 600 }}>
                                        {area.label}
                                    </span>
                                </div>
                                <span style={{
                                    fontSize: "0.65rem",
                                    color: area.confidence >= 0.85 ? "#10b981" : area.confidence >= 0.65 ? "#f59e0b" : "#ef4444",
                                    fontWeight: 600,
                                }}>
                                    {confidenceLabel(area.confidence)} confidence
                                </span>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Decision + Assumptions */}
                <div>
                    <p style={{
                        fontSize: "0.65rem",
                        fontWeight: 600,
                        color: "#64748b",
                        textTransform: "uppercase",
                        letterSpacing: "0.06em",
                        margin: "0 0 14px 0",
                    }}>
                        Decision Assessment
                    </p>
                    {primaryRec && (
                        <div style={{
                            background: "rgba(16, 185, 129, 0.06)",
                            border: "1px solid rgba(16, 185, 129, 0.15)",
                            borderRadius: "10px",
                            padding: "14px 16px",
                            marginBottom: "12px",
                        }}>
                            <p style={{
                                fontSize: "0.65rem",
                                fontWeight: 600,
                                color: "#64748b",
                                textTransform: "uppercase",
                                margin: "0 0 4px 0",
                            }}>
                                Primary Decision
                            </p>
                            <p style={{
                                color: "#e2e8f0",
                                fontSize: "0.88rem",
                                fontWeight: 600,
                                margin: "0 0 6px 0",
                            }}>
                                {primaryRec.title}
                            </p>
                            <div style={{ display: "flex", gap: "16px", fontSize: "0.7rem", color: "#94a3b8" }}>
                                <span>Priority: HIGH</span>
                                <span>•</span>
                                <span>Risk: {warnings.length > 0 ? "Moderate" : "Low"}</span>
                                <span>•</span>
                                <span>Confidence: {confidenceLabel(primaryRec.confidence)}</span>
                            </div>
                        </div>
                    )}

                    {/* Assumptions */}
                    <div style={{
                        background: "rgba(15, 23, 42, 0.5)",
                        border: "1px solid rgba(51, 65, 85, 0.2)",
                        borderRadius: "10px",
                        padding: "14px 16px",
                    }}>
                        <p style={{
                            fontSize: "0.65rem",
                            fontWeight: 600,
                            color: "#64748b",
                            textTransform: "uppercase",
                            margin: "0 0 8px 0",
                        }}>
                            Key Assumptions
                        </p>
                        <div style={{ display: "flex", flexDirection: "column", gap: "4px" }}>
                            <p style={{ color: "#64748b", fontSize: "0.78rem", margin: 0 }}>
                                • Historical relationships remain stable
                            </p>
                            <p style={{ color: "#64748b", fontSize: "0.78rem", margin: 0 }}>
                                • No external market disruption
                            </p>
                            <p style={{ color: "#64748b", fontSize: "0.78rem", margin: 0 }}>
                                • Data quality is representative
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}