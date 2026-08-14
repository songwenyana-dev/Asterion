import type { DashboardSchema } from "../types/dashboard";

type Props = {
    dashboard: DashboardSchema | null;
};

function KPICards({ dashboard }: Props) {

    const cards = [
        {
            title: "Health Score",
            value: dashboard?.executive_summary?.dataset_health_score ?? "--"
        },
        {
            title: "Rows",
            value: dashboard?.overview?.rows ?? "--"
        },
        {
            title: "Columns",
            value: dashboard?.overview?.columns ?? "--"
        },
        {
            title: "ML Ready",
            value: dashboard?.executive_summary?.ready_for_machine_learning
                ? "YES"
                : "NO"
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
                    <h3>{card.title}</h3>

                    <h1
                        style={{
                            marginTop: "15px",
                            fontSize: "2.4rem"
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