import { useEffect, useState } from "react";
import api from "../api/asterion";

import type { DashboardSchema } from "../types/dashboard";

type Props = {
    dashboard: DashboardSchema | null;
};

function DatasetExplorer({ dashboard }: Props) {

    const [preview, setPreview] = useState<any>(null);

    useEffect(() => {

        if (!dashboard?.dataset?.dataset_id) return;

        api
            .get(`/datasets/${dashboard.dataset.dataset_id}/preview`)
            .then((response) => {
                setPreview(response.data);
            });

    }, [dashboard]);

    if (!dashboard) return null;

    return (
        <div
            style={{
                background: "#1e293b",
                borderRadius: 14,
                padding: 25,
                marginBottom: 20,
                overflowX: "auto"
            }}
        >
            <h2>Dataset Explorer</h2>

            {!preview ? (
                <p style={{ marginTop: 20 }}>
                    Loading dataset...
                </p>
            ) : (
                <table
                    style={{
                        width: "100%",
                        marginTop: 20,
                        borderCollapse: "collapse"
                    }}
                >
                    <thead>
                        <tr>
                            {preview.columns.map((column: string) => (
                                <th
                                    key={column}
                                    style={{
                                        textAlign: "left",
                                        padding: "12px",
                                        borderBottom: "1px solid #334155"
                                    }}
                                >
                                    {column}
                                </th>
                            ))}
                        </tr>
                    </thead>

                    <tbody>
                        {preview.rows.map((row: any, index: number) => (
                            <tr key={index}>
                                {preview.columns.map((column: string) => (
                                    <td
                                        key={column}
                                        style={{
                                            padding: "10px",
                                            borderBottom: "1px solid #334155"
                                        }}
                                    >
                                        {String(row[column])}
                                    </td>
                                ))}
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
        </div>
    );
}

export default DatasetExplorer;