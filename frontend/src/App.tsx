import { useState } from "react";

import UploadDataset from "./components/upload/UploadDataset";
import KPICards from "./components/KPICards";
import DatasetOverview from "./components/DatasetOverview";
import DatasetExplorer from "./components/DatasetExplorer";
import StatisticsPanel from "./components/StatisticsPanel";
import AnalyticsPanel from "./components/AnalyticsPanel";
import PredictivePanel from "./components/PredictivePanel";
import ForecastingPanel from "./components/ForecastingPanel";
import OptimizationPanel from "./components/OptimizationPanel";
import Visualizations from "./components/Visualizations";
import Insights from "./components/Insights";
import ReasoningChains from "./components/ReasoningChains";
import QuestionAnswering from "./components/QuestionAnswering";
import ReasoningTimeline from "./components/intelligence/ReasoningTimeline";
import ExecutiveDecisionBrief from "./components/intelligence/ExecutiveDecisionBrief";
import InvestorDecisionSummary from "./components/intelligence/InvestorDecisionSummary";
import BusinessImpactCard from "./components/intelligence/BusinessImpactCard";

import type { DashboardSchema } from "./types/dashboard";

function App() {

    const [dashboard, setDashboard] = useState<DashboardSchema | null>(null);
    const [intelligence, setIntelligence] = useState<any>(null);
    const [showAdvanced, setShowAdvanced] = useState(false);

    const handleUploadComplete = (data: DashboardSchema | { dashboard: DashboardSchema; intelligence: any }) => {
        if ("dashboard" in data && "intelligence" in data) {
            setDashboard(data.dashboard);
            setIntelligence(data.intelligence);
        } else {
            setDashboard(data);
            setIntelligence(null);
        }
    };

    return (
        <div style={{
            minHeight: "100vh",
            background: "linear-gradient(180deg, #0a0f1e 0%, #0f172a 100%)",
            color: "#e2e8f0",
            fontFamily: "'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif",
        }}>
            {/* Header */}
            <header style={{
                background: "rgba(15, 23, 42, 0.95)",
                borderBottom: "1px solid rgba(51, 65, 85, 0.5)",
                padding: "20px 40px",
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                position: "sticky",
                top: 0,
                zIndex: 40,
                backdropFilter: "blur(12px)",
            }}>
                <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
                    <div style={{
                        width: "36px",
                        height: "36px",
                        borderRadius: "10px",
                        background: "linear-gradient(135deg, #3b82f6, #8b5cf6)",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        fontSize: "1.2rem",
                        fontWeight: 700,
                    }}>
                        A
                    </div>
                    <h1 style={{
                        fontSize: "1.4rem",
                        fontWeight: 700,
                        letterSpacing: "-0.02em",
                        margin: 0,
                        color: "#f1f5f9",
                    }}>
                        ASTERION
                    </h1>
                </div>
                <span style={{
                    fontSize: "0.75rem",
                    color: "#64748b",
                    fontWeight: 500,
                }}>
                    Decision Intelligence Platform
                </span>
            </header>

            {/* Main Content */}
            <main style={{ maxWidth: "1400px", margin: "0 auto", padding: "32px 40px" }}>
                {/* Upload Section */}
                <section style={{ marginBottom: "32px" }}>
                    <UploadDataset onUploadComplete={handleUploadComplete} />
                </section>

                {/* Intelligence Layer */}
                {intelligence && (
                    <section style={{ marginBottom: "32px" }}>
                        <InvestorDecisionSummary
                            primaryRecommendation={
                                intelligence.trace?.steps?.find((s: any) => s.type === "recommendation")
                            }
                            trace={intelligence.trace}
                            overview={dashboard?.overview}
                        />
                        <BusinessImpactCard trace={intelligence.trace} />
                        <ExecutiveDecisionBrief
                            report={intelligence.report}
                            trace={intelligence.trace}
                            overview={dashboard?.overview}
                        />
                        <ReasoningTimeline steps={intelligence.trace?.steps ?? []} />
                    </section>
                )}

                {/* Dashboard Layer */}
                {dashboard && (
                    <>
                        <section style={{ marginBottom: "24px" }}>
                            <KPICards dashboard={dashboard} />
                        </section>

                        <div style={{
                            display: "grid",
                            gridTemplateColumns: "1fr 1fr",
                            gap: "24px",
                            marginBottom: "24px",
                        }}>
                            <DatasetOverview dashboard={dashboard} />
                            <DatasetExplorer dashboard={dashboard} />
                        </div>

                        {/* Advanced Analysis Toggle */}
                        <button
                            onClick={() => setShowAdvanced(!showAdvanced)}
                            style={{
                                background: "rgba(51, 65, 85, 0.3)",
                                border: "1px solid rgba(51, 65, 85, 0.4)",
                                borderRadius: "8px",
                                color: "#94a3b8",
                                padding: "10px 20px",
                                cursor: "pointer",
                                fontSize: "0.8rem",
                                fontWeight: 500,
                                marginBottom: "20px",
                                width: "100%",
                            }}
                        >
                            {showAdvanced ? "▲ Hide" : "▼ Show"} Advanced Analysis
                        </button>

                        {showAdvanced && (
                            <>
                                <section style={{ marginBottom: "24px" }}>
                                    <StatisticsPanel dashboard={dashboard} />
                                </section>

                                <section style={{ marginBottom: "24px" }}>
                                    <AnalyticsPanel dashboard={dashboard} />
                                </section>

                                <div style={{
                                    display: "grid",
                                    gridTemplateColumns: "1fr 1fr",
                                    gap: "24px",
                                    marginBottom: "24px",
                                }}>
                                    <PredictivePanel dashboard={dashboard} />
                                    <ForecastingPanel dashboard={dashboard} />
                                </div>

                                <section style={{ marginBottom: "24px" }}>
                                    <OptimizationPanel dashboard={dashboard} />
                                </section>

                                <section style={{ marginBottom: "24px" }}>
                                    <Visualizations dashboard={dashboard} />
                                </section>

                                <section style={{ marginBottom: "24px" }}>
                                    <Insights dashboard={dashboard} />
                                </section>
                            </>
                        )}
                    </>
                )}

                {/* Reasoning & Q&A Layer */}
                {dashboard && (
                    <>
                        <ReasoningChains
                            dashboard={dashboard}
                        />

                        <QuestionAnswering
                            datasetId={dashboard?.dataset?.dataset_id ?? null}
                        />
                    </>
                )}

                {/* Empty State */}
                {!dashboard && !intelligence && (
                    <div style={{
                        textAlign: "center",
                        padding: "80px 40px",
                        color: "#64748b",
                    }}>
                        <div style={{
                            fontSize: "3rem",
                            marginBottom: "16px",
                        }}>
                            📊
                        </div>
                        <h2 style={{
                            fontSize: "1.5rem",
                            fontWeight: 600,
                            color: "#94a3b8",
                            marginBottom: "8px",
                        }}>
                            Upload a Dataset to Begin
                        </h2>
                        <p style={{ fontSize: "0.9rem", maxWidth: "400px", margin: "0 auto", lineHeight: 1.6 }}>
                            Asterion will analyze your business data, discover insights, and generate explainable intelligence.
                        </p>
                    </div>
                )}
            </main>

            {/* Footer */}
            <footer style={{
                borderTop: "1px solid rgba(51, 65, 85, 0.3)",
                padding: "20px 40px",
                textAlign: "center",
                fontSize: "0.75rem",
                color: "#475569",
            }}>
                Asterion Decision Intelligence Platform • {new Date().getFullYear()}
            </footer>
        </div>
    );
}

export default App;
