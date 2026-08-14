interface ExecutiveSummaryProps {
    report: {
        id: string;
        summary: string;
        step_count: number;
    } | null;
    trace: {
        id: string;
        steps: Array<{
            id: string;
            stage: string;
            type: string;
            producer: string;
            title: string;
            message: string;
            confidence: number;
        }>;
    };
}

function ExecutiveSummary({ report, trace }: ExecutiveSummaryProps) {
    const confidentSteps = (trace?.steps ?? []).filter((s: any) => s.confidence > 0);
    const avgConfidence = confidentSteps.length > 0
        ? confidentSteps.reduce((sum: number, s: any) => sum + s.confidence, 0) / confidentSteps.length
        : 0;

    const recommendations = (trace?.steps ?? []).filter((s: any) => s.type === 'recommendation');
    const warnings = (trace?.steps ?? []).filter((s: any) => s.type === 'warning');
    const producers = [...new Set((trace?.steps ?? []).map((s: any) => s.producer))];

    const producerLabel = (name: string): string => {
        const labels: Record<string, string> = {
            "OptimizationEngine": "Strategic Optimization",
            "ForecastingEngine": "Demand Forecast",
            "IntelligenceEngine": "Business Assessment",
        };
        return labels[name] || name.replace("Engine", " Analysis");
    };

    return (
        <div style={{
            background: "linear-gradient(135deg, #1a2332 0%, #1e293b 100%)",
            border: "1px solid rgba(51, 65, 85, 0.4)",
            borderRadius: "16px",
            padding: "32px",
            marginBottom: "24px",
        }}>
            {/* Header Row */}
            <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-start',
                marginBottom: "24px",
            }}>
                <div>
                    <h2 style={{
                        fontSize: "1.5rem",
                        fontWeight: 700,
                        color: "#f1f5f9",
                        margin: "0 0 6px 0",
                        letterSpacing: "-0.01em",
                    }}>
                        Executive Intelligence
                    </h2>
                    <p style={{
                        fontSize: "0.8rem",
                        color: "#64748b",
                        margin: 0,
                    }}>
                        Analysis by {producers.map(producerLabel).join(", ")}
                    </p>
                </div>
                {avgConfidence > 0 && (
                    <div style={{
                        background: avgConfidence >= 0.8
                            ? "linear-gradient(135deg, #065f46, #047857)"
                            : avgConfidence >= 0.6
                                ? "linear-gradient(135deg, #92400e, #b45309)"
                                : "linear-gradient(135deg, #7f1d1d, #991b1b)",
                        padding: "10px 20px",
                        borderRadius: "12px",
                        textAlign: "center",
                    }}>
                        <div style={{ fontSize: "1.5rem", fontWeight: 700 }}>
                            {Math.round(avgConfidence * 100)}%
                        </div>
                        <div style={{ fontSize: "0.7rem", opacity: 0.85, marginTop: "2px" }}>
                            Confidence
                        </div>
                    </div>
                )}
            </div>

            {/* Report Summary */}
            {report?.summary ? (
                <div style={{
                    background: "rgba(15, 23, 42, 0.6)",
                    border: "1px solid rgba(51, 65, 85, 0.3)",
                    borderRadius: "12px",
                    padding: "20px 24px",
                    marginBottom: "24px",
                }}>
                    <p style={{
                        fontSize: "0.9rem",
                        lineHeight: 1.7,
                        color: "#cbd5e1",
                        whiteSpace: 'pre-line',
                        margin: 0,
                    }}>
                        {report.summary}
                    </p>
                </div>
            ) : (
                <div style={{
                    background: "rgba(15, 23, 42, 0.6)",
                    border: "1px solid rgba(51, 65, 85, 0.3)",
                    borderRadius: "12px",
                    padding: "20px 24px",
                    marginBottom: "24px",
                }}>
                    <p style={{ color: "#64748b", fontSize: "0.9rem", margin: 0 }}>
                        Waiting for dataset analysis...
                    </p>
                </div>
            )}

            {/* Recommendations & Warnings Grid */}
            <div style={{
                display: "grid",
                gridTemplateColumns: "1fr 1fr",
                gap: "20px",
            }}>
                {recommendations.length > 0 && (
                    <div>
                        <h3 style={{
                            fontSize: "0.75rem",
                            fontWeight: 600,
                            color: "#64748b",
                            textTransform: "uppercase",
                            letterSpacing: "0.05em",
                            marginBottom: "12px",
                        }}>
                            ◆ Recommendations
                        </h3>
                        <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                            {(recommendations as any[]).slice(0, 5).map((item: any, index: number) => (
                                <div key={index} style={{
                                    background: "rgba(16, 185, 129, 0.08)",
                                    border: "1px solid rgba(16, 185, 129, 0.15)",
                                    borderRadius: "8px",
                                    padding: "10px 14px",
                                    fontSize: "0.85rem",
                                    color: "#d1fae5",
                                }}>
                                    {item.title}
                                </div>
                            ))}
                        </div>
                    </div>
                )}

                {warnings.length > 0 && (
                    <div>
                        <h3 style={{
                            fontSize: "0.75rem",
                            fontWeight: 600,
                            color: "#64748b",
                            textTransform: "uppercase",
                            letterSpacing: "0.05em",
                            marginBottom: "12px",
                        }}>
                            ⚠ Warnings & Risks
                        </h3>
                        <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                            {(warnings as any[]).slice(0, 5).map((item: any, index: number) => (
                                <div key={index} style={{
                                    background: "rgba(245, 158, 11, 0.08)",
                                    border: "1px solid rgba(245, 158, 11, 0.15)",
                                    borderRadius: "8px",
                                    padding: "10px 14px",
                                    fontSize: "0.85rem",
                                    color: "#fef3c7",
                                }}>
                                    {item.title}
                                </div>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}

export default ExecutiveSummary;
