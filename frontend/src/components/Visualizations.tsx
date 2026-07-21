import Plot from "react-plotly.js";

type Props = {
    dashboard: any;
};

function Visualizations({ dashboard }: Props) {

    const visualizations =
        dashboard?.visualizations ?? {};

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

            {!visualizations ? (
                <p>Waiting for analysis...</p>
            ) : (
                <>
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
                </>
            )}
        </div>
    );
}

export default Visualizations;