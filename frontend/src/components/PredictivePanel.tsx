type Props = {
    dashboard: any;
};

export default function PredictivePanel({ dashboard }: Props) {

    if (!dashboard) return null;

    const predictive = dashboard.predictive;

    if (!predictive || !predictive.available) {
        return (
            <div
                style={{
                    marginTop: 35,
                    background: "#1e293b",
                    padding: 25,
                    borderRadius: 12
                }}
            >
                <h2>Predictive Intelligence</h2>

                <p>
                    No predictive model could be generated for this dataset.
                </p>
            </div>
        );
    }

    return (

        <div
            style={{
                marginTop: 35,
                background: "#1e293b",
                padding: 25,
                borderRadius: 12
            }}
        >

            <h2
                style={{
                    marginBottom: 25
                }}
            >
                Predictive Intelligence
            </h2>

            <div
                style={{
                    display: "grid",
                    gridTemplateColumns: "repeat(2,1fr)",
                    gap: 30
                }}
            >

                <div>

                    <h3>Prediction Summary</h3>

                    <table>

                        <tbody>

                            <tr>
                                <td>Problem Type</td>
                                <td>{predictive.problem_type}</td>
                            </tr>

                            <tr>
                                <td>Target Variable</td>
                                <td>{predictive.target}</td>
                            </tr>

                            <tr>
                                <td>Model</td>
                                <td>{predictive.model}</td>
                            </tr>

                        </tbody>

                    </table>

                </div>

                <div>

                    <h3>Performance</h3>

                    <table>

                        <tbody>

                            {(Object.entries(predictive.metrics) as [string, unknown][])
                                .map(([metric, value]) => (

                                    <tr key={metric}>

                                        <td>{metric.toUpperCase()}</td>

                                        <td>
                                            {value == null ? "N/A" : String(value)}
                                        </td>

                                    </tr>

                                ))}

                        </tbody>

                    </table>

                </div>

            </div>

            <div
                style={{
                    marginTop: 35
                }}
            >

                <h3>Top Predictive Features</h3>

                <table
                    style={{
                        width: "100%"
                    }}
                >

                    <thead>

                        <tr>

                            <th align="left">Feature</th>

                            <th align="left">Importance</th>

                        </tr>

                    </thead>

                    <tbody>

                        {predictive.top_features.map(
                            (item: any, index: number) => (

                                <tr key={index}>

                                    <td>{item.feature}</td>

                                    <td>{item.importance}</td>

                                </tr>

                            )
                        )}

                    </tbody>

                </table>

            </div>

        </div>

    );

}