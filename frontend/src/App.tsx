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

function App() {

    const [dashboard, setDashboard] = useState<any>(null);

    const handleUploadComplete = (data: any) => {

        console.log("========== APP RECEIVED ==========");
        console.log(data);
        console.log(data.optimization);
        console.log("==================================");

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

        </div>

    );

}

export default App;