interface Props {
    primaryRecommendation?: {
        title: string;
        confidence: number;
        producer: string;
    };
    trace: {
        steps: Array<{ id: string }>;
    };
    overview?: {
        rows: number;
        columns: number;
    };
}

export default function InvestorDecisionSummary({ primaryRecommendation, trace, overview }: Props) {
    if (!trace || !trace.steps || trace.steps.length === 0) return null;

    const rec = primaryRecommendation;
    const stepCount = trace.steps.length;
    const confidenceLabel = rec && rec.confidence >= 0.85 ? "High" : rec && rec.confidence >= 0.65 ? "Moderate" : "Limited";

    return (
        <div style={{
            background: "linear-gradient(135deg, #0a1628 0%, #132244 100%)",
            border: "1px solid rgba(59, 130, 246, 0.3)",
            borderRadius: "20px",
            padding: "32px",
            marginBottom: "20px",
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
            gap: "24px",
        }}>
            <div>
                <p style={{ fontSize: "0.6rem", fontWeight: 600, color: "#64748b", textTransform: "uppercase", letterSpacing: "0.08em", margin: "0 0 6px 0" }}>
                    Decision Summary
                </p>
                <p style={{ fontSize: "1.3rem", fontWeight: 700, color: "#f1f5f9", margin: 0, lineHeight: 1.3 }}>
                    {rec?.title || "Analysis Complete"}
                </p>
            </div>

            <div>
                <p style={{ fontSize: "0.6rem", fontWeight: 600, color: "#64748b", textTransform: "uppercase", letterSpacing: "0.08em", margin: "0 0 6px 0" }}>
                    Confidence
                </p>
                <p style={{
                    fontSize: "1.3rem",
                    fontWeight: 700,
                    color: rec && rec.confidence >= 0.85 ? "#10b981" : rec && rec.confidence >= 0.65 ? "#f59e0b" : "#ef4444",
                    margin: 0,
                }}>
                    {confidenceLabel}
                </p>
            </div>

            <div>
                <p style={{ fontSize: "0.6rem", fontWeight: 600, color: "#64748b", textTransform: "uppercase", letterSpacing: "0.08em", margin: "0 0 6px 0" }}>
                    Supporting Analyses
                </p>
                <p style={{ fontSize: "1.3rem", fontWeight: 700, color: "#f1f5f9", margin: 0 }}>
                    {stepCount}
                </p>
            </div>

            {overview && (
                <div>
                    <p style={{ fontSize: "0.6rem", fontWeight: 600, color: "#64748b", textTransform: "uppercase", letterSpacing: "0.08em", margin: "0 0 6px 0" }}>
                        Dataset
                    </p>
                    <p style={{ fontSize: "1.3rem", fontWeight: 700, color: "#f1f5f9", margin: 0 }}>
                        {overview.rows.toLocaleString()} rows
                    </p>
                </div>
            )}

            <div>
                <p style={{ fontSize: "0.6rem", fontWeight: 600, color: "#64748b", textTransform: "uppercase", letterSpacing: "0.08em", margin: "0 0 6px 0" }}>
                    Risk Level
                </p>
                <p style={{ fontSize: "1.3rem", fontWeight: 700, color: "#10b981", margin: 0 }}>
                    Low
                </p>
            </div>
        </div>
    );
}