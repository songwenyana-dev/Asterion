import type { DashboardSchema } from "../types/dashboard";

type Props = {
    dashboard: DashboardSchema | null;
};

function ExecutiveSummary({ dashboard }: Props) {

    return (
        <div
            style={{
                background: "#1e293b",
                borderRadius: "14px",
                padding: "25px",
                marginBottom: "20px"
            }}
        >
            <h2>Executive Summary</h2>

            <p
                style={{
                    marginTop: "15px",
                    lineHeight: "1.8"
                }}
            >
                {
                    dashboard?.executive_summary?.overall_assessment ??
                    "Waiting for dataset..."
                }
            </p>

            <div
                style={{
                    marginTop: "20px"
                }}
            >
                {(dashboard?.executive_summary?.recommendations ?? []).map(
                    (item: string, index: number) => (
                        <p key={index}>
                            • {item}
                        </p>
                    )
                )}
            </div>
        </div>
    );
}

export default ExecutiveSummary;