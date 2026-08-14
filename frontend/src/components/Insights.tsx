import type { DashboardSchema } from "../types/dashboard";

type Props = {
    dashboard: DashboardSchema | null;
};

function Insights({ dashboard }: Props) {

    const insights = dashboard?.insights?.insights ?? [];

    const recommendations =
        dashboard?.recommendations?.business_recommendations ?? [];

    const nextActions =
        dashboard?.recommendations?.next_actions ?? [];

    return (
        <div
            style={{
                background: "#1e293b",
                borderRadius: "14px",
                padding: "25px",
                marginBottom: "20px"
            }}
        >
            <h2>Business Intelligence</h2>

            <h3 style={{ marginTop: "25px" }}>
                Insights
            </h3>

            {insights.length === 0 ? (
                <p>Waiting for analysis...</p>
            ) : (
                <ul>
                    {insights.map((item: string, index: number) => (
                        <li
                            key={index}
                            style={{
                                marginTop: "10px"
                            }}
                        >
                            {item}
                        </li>
                    ))}
                </ul>
            )}

            <h3
                style={{
                    marginTop: "30px"
                }}
            >
                Recommendations
            </h3>

            <ul>
                {recommendations.map((item: string, index: number) => (
                    <li
                        key={index}
                        style={{
                            marginTop: "10px"
                        }}
                    >
                        {item}
                    </li>
                ))}
            </ul>

            <h3
                style={{
                    marginTop: "30px"
                }}
            >
                Next Actions
            </h3>

            <ul>
                {nextActions.map((item: string, index: number) => (
                    <li
                        key={index}
                        style={{
                            marginTop: "10px"
                        }}
                    >
                        {item}
                    </li>
                ))}
            </ul>

        </div>
    );
}

export default Insights;