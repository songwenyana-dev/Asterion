import { useState } from "react";
import api from "../../api/asterion";

type Props = {
    onUploadComplete: (dashboard: any) => void;
};

function UploadDataset({ onUploadComplete }: Props) {

    const [loading, setLoading] = useState(false);

    async function upload(event: React.ChangeEvent<HTMLInputElement>) {

        const file = event.target.files?.[0];

        if (!file) return;

        const formData = new FormData();

        formData.append("file", file);

        setLoading(true);

        try {

            const response = await api.post(
                "/upload/",
                formData
            );

            console.log("========== SUCCESS ==========");
            console.log(response);
            console.log(response.data);

            onUploadComplete(response.data);

        } catch (error: any) {

            console.log("========== ERROR ==========");
            console.log(error);

            if (error.response) {
                console.log(error.response.data);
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