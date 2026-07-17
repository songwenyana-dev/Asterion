import { useState } from "react";

import UploadDataset from "./components/upload/UploadDataset";
import KPICards from "./components/KPICards";
import DatasetOverview from "./components/DatasetOverview";
import ExecutiveSummary from "./components/ExecutiveSummary";
import Insights from "./components/Insights";

function App() {

    const [dashboard, setDashboard] = useState<any>(null);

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

            <UploadDataset onUploadComplete={setDashboard} />

            <KPICards dashboard={dashboard} />

            <DatasetOverview dashboard={dashboard} />

            <ExecutiveSummary dashboard={dashboard} />

            <Insights dashboard={dashboard} />

        </div>
    );
}

export default App;