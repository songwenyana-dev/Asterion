import type { DashboardSchema } from "../types/dashboard";

type Props = {
    dashboard: DashboardSchema | null;
};

export default function AnalyticsPanel({ dashboard }: Props) {

    if (!dashboard) return null;

    const analytics = dashboard.analytics;

    if (!analytics) {
        return (
            <div
                style={{
                    marginTop: 30,
                    padding: 25,
                    background: "#1e293b",
                    borderRadius: 12
                }}
            >
                <h2>Enterprise Analytics</h2>

                <p>Waiting for analytics...</p>
            </div>
        );
    }

    const quality = analytics.quality_metrics;

    const ml = analytics.machine_learning_readiness;

    const correlations = analytics.strongest_correlations;

    const outliers = analytics.outliers;

    const missing = analytics.missing_patterns;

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
                Enterprise Analytics
            </h2>


            <div
                style={{
                    display: "grid",
                    gridTemplateColumns: "repeat(2,1fr)",
                    gap: 30
                }}
            >

                <div>

                    <h3>Data Quality</h3>

                    <table>

                        <tbody>

                            <tr>
                                <td>Rows</td>
                                <td>{quality.rows}</td>
                            </tr>

                            <tr>
                                <td>Columns</td>
                                <td>{quality.columns}</td>
                            </tr>

                            <tr>
                                <td>Missing Values</td>
                                <td>{quality.missing_values}</td>
                            </tr>

                            <tr>
                                <td>Duplicate Rows</td>
                                <td>{quality.duplicate_rows}</td>
                            </tr>

                            <tr>
                                <td>Numeric Columns</td>
                                <td>{quality.numeric_columns}</td>
                            </tr>

                            <tr>
                                <td>Categorical Columns</td>
                                <td>{quality.categorical_columns}</td>
                            </tr>

                        </tbody>

                    </table>

                </div>


                <div>

                    <h3>Machine Learning Readiness</h3>

                    <table>

                        <tbody>

                            <tr>
                                <td>Ready</td>
                                <td>
                                    {ml.ready ? "YES" : "NO"}
                                </td>
                            </tr>

                            <tr>
                                <td>Numeric Features</td>
                                <td>
                                    {ml.numeric_features}
                                </td>
                            </tr>

                            <tr>
                                <td>Potential Targets</td>
                                <td>
                                    {ml.potential_targets.join(", ")}
                                </td>
                            </tr>

                        </tbody>

                    </table>

                </div>

            </div>


            <div
                style={{
                    marginTop: 40
                }}
            >

                <h3>Strongest Correlations</h3>

                <table
                    style={{
                        width: "100%"
                    }}
                >

                    <thead>

                        <tr>

                            <th align="left">
                                Column 1
                            </th>

                            <th align="left">
                                Column 2
                            </th>

                            <th align="left">
                                Correlation
                            </th>

                        </tr>

                    </thead>

                    <tbody>

                        {
                            correlations.map(
                                (item: any, index: number) => (

                                    <tr key={index}>

                                        <td>
                                            {item.column_1}
                                        </td>

                                        <td>
                                            {item.column_2}
                                        </td>

                                        <td>
                                            {item.correlation.toFixed(3)}
                                        </td>

                                    </tr>

                                )
                            )
                        }

                    </tbody>

                </table>

            </div>


            <div
                style={{
                    marginTop: 40
                }}
            >

                <h3>Outlier Summary</h3>

                <table>

                    <tbody>

                        {
                            Object.entries(outliers).map(

                                ([column, count]) => (

                                    <tr key={column}>

                                        <td>{column}</td>

                                        <td>{count as number}</td>

                                    </tr>

                                )

                            )
                        }

                    </tbody>

                </table>

            </div>


            <div
                style={{
                    marginTop: 40
                }}
            >

                <h3>Missing Value Pattern</h3>

                <table>

                    <tbody>

                        {
                            Object.entries(missing).map(

                                ([column, value]: any) => (

                                    <tr key={column}>

                                        <td>{column}</td>

                                        <td>

                                            {value.percentage}%

                                        </td>

                                    </tr>

                                )

                            )
                        }

                    </tbody>

                </table>

            </div>

        </div>

    );

}