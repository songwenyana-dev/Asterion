import type { DashboardSchema } from "../types/dashboard";

type Props = {
    dashboard: DashboardSchema | null;
};

function KPICards({ dashboard }: Props) {

    const healthScore = dashboard?.executive_summary?.dataset_health_score ?? 0;
    const healthLabel = healthScore >= 90 ? "Excellent" : healthScore >= 75 ? "Good" : healthScore >= 60 ? "Fair" : "Needs Attention";

    const cards = [
        {
            title: "Business Readiness",
            value: healthScore ? `${healthScore} — ${healthLabel}` : "--"
        },
        {
            title: "Dataset Size",
            value: dashboard?.overview?.rows
                ? `${dashboard.overview.rows.toLocaleString()} rows`
                : "--"
        },
        {
            title: "Data Quality",
            value: dashboard?.overview?.missing_values === 0
                ? "Complete"
                : dashboard?.overview?.missing_values
                    ? `${dashboard.overview.missing_values} missing`
                    : "--"
        },
        {
            title: "ML Ready",
            value: dashboard?.executive_summary?.ready_for_machine_learning
                ? "Ready"
                : "Not Ready"
        }
    ];

    return (
        <div
            style={{
                display: "grid",
                gridTemplateColumns: "repeat(4,1fr)",
                gap: "20px",
                marginBottom: "30px"
            }}
        >
            {cards.map(card => (
                <div
                    key={card.title}
                    style={{
                        background: "#1e293b",
                        borderRadius: "14px",
                        padding: "25px"
                    }}
                >
                    <h3 style={{
                        fontSize: "0.75rem",
                        fontWeight: 600,
                        color: "#94a3b8",
                        textTransform: "uppercase",
                        letterSpacing: "0.05em",
                        margin: 0,
                    }}>
                        {card.title}
                    </h3>

                    <h1
                        style={{
                            marginTop: "15px",
                            fontSize: "1.6rem",
                            fontWeight: 700,
                            color: "#f1f5f9",
                        }}
                    >
                        {card.value}
                    </h1>
                </div>
            ))}
        </div>
    );
}

export default KPICards;