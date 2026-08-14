import Plot from "react-plotly.js";

import type { DashboardSchema, VisualizationSchema } from "../types/dashboard";

type Props = {
    dashboard: DashboardSchema | null;
};

function Visualizations({ dashboard }: Props) {

    const visualizations: VisualizationSchema | null =
        dashboard?.visualizations ?? null;

    if (!visualizations) {
        return (
            <div
                style={{
                    background: "#1e293b",
                    borderRadius: 14,
                    padding: 25,
                    marginBottom: 20
                }}
            >
                <h2>Interactive Visualizations</h2>

                <p>Waiting for analysis...</p>
            </div>
        );
    }

    return (
        <div
            style={{
                background: "#1e293b",
                borderRadius: 14,
                padding: 25,
                marginBottom: 20
            }}
        >
            <h2>Interactive Visualizations</h2>

            {visualizations.histograms?.map(
                (column: string) => (
                    <div
                        key={column}
                        style={{ marginTop: 30 }}
                    >
                        <h3>{column}</h3>

                        <Plot
                            data={[
                                {
                                    type: "histogram",
                                    x: [],
                                },
                            ]}
                            layout={{
                                width: 700,
                                height: 400,
                                title: column,
                                paper_bgcolor: "#1e293b",
                                plot_bgcolor: "#1e293b",
                                font: {
                                    color: "white",
                                },
                            }}
                        />
                    </div>
                )
            )}
        </div>
    );
}

export default Visualizations;