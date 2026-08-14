import type { DashboardSchema } from "../types/dashboard";

type Props = {
    dashboard: DashboardSchema | null;
};

function DatasetOverview({ dashboard }: Props) {

    const overview = dashboard?.overview;

    return (
        <div
            style={{
                background: "#1e293b",
                borderRadius: "14px",
                padding: "25px",
                marginBottom: "20px"
            }}
        >
            <h2>Dataset Overview</h2>

            {!overview ? (
                <p style={{ marginTop: "15px" }}>
                    Waiting for dataset...
                </p>
            ) : (
                <table
                    style={{
                        width: "100%",
                        marginTop: "20px",
                        borderCollapse: "collapse"
                    }}
                >
                    <tbody>

                        <Row
                            label="Dataset"
                            value={dashboard?.dataset?.filename}
                        />

                        <Row
                            label="Rows"
                            value={overview.rows}
                        />

                        <Row
                            label="Columns"
                            value={overview.columns}
                        />

                        <Row
                            label="Missing Values"
                            value={overview.missing_values}
                        />

                        <Row
                            label="Duplicate Rows"
                            value={overview.duplicate_rows}
                        />

                        <Row
                            label="Memory Usage"
                            value={`${overview.memory_usage_kb} KB`}
                        />

                    </tbody>
                </table>
            )}
        </div>
    );
}

function Row({
    label,
    value
}: {
    label: string;
    value: any;
}) {
    return (
        <tr>
            <td
                style={{
                    padding: "10px 0",
                    fontWeight: 600
                }}
            >
                {label}
            </td>

            <td
                style={{
                    padding: "10px 0"
                }}
            >
                {value}
            </td>
        </tr>
    );
}

export default DatasetOverview;