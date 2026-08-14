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
import ExecutiveSummary from "./components/ExecutiveSummary";
import Insights from "./components/Insights";
import ReasoningChains from "./components/ReasoningChains";
import QuestionAnswering from "./components/QuestionAnswering";

import type { DashboardSchema } from "./types/dashboard";

function App() {

    const [dashboard, setDashboard] = useState<DashboardSchema | null>(null);

    const handleUploadComplete = (data: DashboardSchema) => {

        setDashboard(data);

    };

    return (

        <div
            style={{
                minHeight: "100vh",
                background: "#0f172a",
                color: "white",
                padding: "40px",
                fontFamily: "Inter, Arial, sans-serif"
            }}
        >

            <h1
                style={{
                    fontSize: "3rem",
                    marginBottom: "30px"
                }}
            >
                ASTERION
            </h1>

            <UploadDataset
                onUploadComplete={handleUploadComplete}
            />

            <KPICards
                dashboard={dashboard}
            />

            <DatasetOverview
                dashboard={dashboard}
            />

            <DatasetExplorer
                dashboard={dashboard}
            />

            <StatisticsPanel
                dashboard={dashboard}
            />

            <AnalyticsPanel
                dashboard={dashboard}
            />

            <PredictivePanel
                dashboard={dashboard}
            />

            <ForecastingPanel
                dashboard={dashboard}
            />

            <OptimizationPanel
                dashboard={dashboard}
            />

            <Visualizations
                dashboard={dashboard}
            />

            <ExecutiveSummary
                dashboard={dashboard}
            />

            <Insights
                dashboard={dashboard}
            />

            <ReasoningChains
                dashboard={dashboard}
            />

            <QuestionAnswering
                datasetId={dashboard?.dataset?.dataset_id ?? null}
            />

        </div>

    );

}

export default App;