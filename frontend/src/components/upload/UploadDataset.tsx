import { useState } from "react";
import api from "../../api/asterion";

import type { DashboardSchema } from "../../types/dashboard";

type Props = {
    onUploadComplete: (dashboard: DashboardSchema) => void;
};

function UploadDataset({ onUploadComplete }: Props) {

    const [loading, setLoading] = useState(false);

    async function upload(event: React.ChangeEvent<HTMLInputElement>) {

        const file = event.target.files?.[0];

        if (!file) {
            return;
        }

        const formData = new FormData();

        formData.append("file", file);

        setLoading(true);

        try {

            const response = await api.post(
                "/upload/",
                formData
            );

            onUploadComplete(response.data);

        } catch (error: any) {

            if (error.response) {
                alert(JSON.stringify(error.response.data));
            } else {
                alert(error.message);
            }

        } finally {

            setLoading(false);

        }
    }

    return (
        <div style={{ marginBottom: "30px" }}>

            <input
                type="file"
                accept=".csv,.xlsx"
                onChange={upload}
            />

            {loading && (
                <p>Processing dataset...</p>
            )}

        </div>
    );
}

export default UploadDataset;