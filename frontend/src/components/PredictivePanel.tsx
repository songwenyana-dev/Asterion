import type { DashboardSchema } from "../types/dashboard";

interface Props {
    dashboard: DashboardSchema | null;
}

export default function PredictivePanel({ dashboard }: Props) {

    if (!dashboard) return null;

    const predictive = dashboard.predictive;

    if (!predictive?.available) {

        return (

            <div style={{ marginTop: 40 }}>

                <h2>
                    Predictive Intelligence
                </h2>

                <p>
                    No predictive model could be trained.
                </p>

            </div>

        );

    }

    return (

        <div style={{ marginTop: 40 }}>

            <h2>
                Predictive Intelligence
            </h2>

            <h3>
                Prediction Summary
            </h3>

            <table>

                <tbody>

                    <tr>
                        <td><strong>Problem Type</strong></td>
                        <td>{predictive.problem_type}</td>
                    </tr>

                    <tr>
                        <td><strong>Target Variable</strong></td>
                        <td>{predictive.target}</td>
                    </tr>

                    <tr>
                        <td><strong>Model</strong></td>
                        <td>{predictive.model}</td>
                    </tr>

                    <tr>
                        <td><strong>Target Confidence</strong></td>
                        <td>{predictive.target_confidence}%</td>
                    </tr>

                </tbody>

            </table>

            <h3 style={{ marginTop: 30 }}>
                Why Asterion Selected This Target
            </h3>

            <ul>

                {predictive.target_reasoning.map(
                    (reason: string) => (

                        <li key={reason}>
                            {reason}
                        </li>

                    )
                )}

            </ul>

            <h3 style={{ marginTop: 30 }}>
                Model Performance
            </h3>

            <table>

                <tbody>

                    {Object.entries(
                        predictive.metrics
                    ).map(
                        ([metric, value]) => (

                            <tr key={metric}>

                                <td>
                                    {metric.toUpperCase()}
                                </td>

                                <td>
                                    {
                                        value == null
                                            ? "N/A"
                                            : String(value)
                                    }
                                </td>

                            </tr>

                        )
                    )}

                </tbody>

            </table>

            <h3 style={{ marginTop: 30 }}>
                Top Predictive Features
            </h3>

            <table>

                <thead>

                    <tr>

                        <th>
                            Feature
                        </th>

                        <th>
                            Importance
                        </th>

                    </tr>

                </thead>

                <tbody>

                    {predictive.top_features.map(
                        (feature: any) => (

                            <tr key={feature.feature}>

                                <td>
                                    {feature.feature}
                                </td>

                                <td>
                                    {feature.importance.toFixed(4)}
                                </td>

                            </tr>

                        )
                    )}

                </tbody>

            </table>

            <h3 style={{ marginTop: 30 }}>
                Target Rankings
            </h3>

            <table>

                <thead>

                    <tr>

                        <th>Column</th>

                        <th>Score</th>

                        <th>Type</th>

                    </tr>

                </thead>

                <tbody>

                    {predictive.target_rankings.map(
                        (candidate: any) => (

                            <tr key={candidate.column}>

                                <td>
                                    {candidate.column}
                                </td>

                                <td>
                                    {candidate.score}
                                </td>

                                <td>
                                    {
                                        candidate.numeric
                                            ? "Numeric"
                                            : "Categorical"
                                    }
                                </td>

                            </tr>

                        )
                    )}

                </tbody>

            </table>

        </div>

    );

}