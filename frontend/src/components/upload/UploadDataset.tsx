import { useState } from "react";
import api from "../../api/asterion";

type Props = {
    onUploadComplete: (dashboard: any) => void;
};

function UploadDataset({ onUploadComplete }: Props) {

    const [loading, setLoading] = useState(false);

    async function upload(event: React.ChangeEvent<HTMLInputElement>) {

        console.log("UPLOAD FUNCTION TRIGGERED");

        const file = event.target.files?.[0];

        if (!file) {
            console.log("NO FILE SELECTED — exiting early");
            return;
        }

        console.log("FILE SELECTED:", file.name, file.size, file.type);

        const formData = new FormData();

        formData.append("file", file);

        setLoading(true);

        console.log("ABOUT TO CALL API — api.post('/upload/', formData)");

        try {

            const response = await api.post(
                "/upload/",
                formData
            );

            console.log("========== SUCCESS ==========");
            console.log(response);
            console.log(response.data);

            console.log("========== OPTIMIZATION ==========");
            console.log(response.data.optimization);
            console.log("==================================");

            onUploadComplete(response.data);

            console.log("onUploadComplete CALLED SUCCESSFULLY");

        } catch (error: any) {

            console.log("========== ERROR ==========");
            console.log(error);

            if (error.response) {
                console.log("ERROR RESPONSE DATA:", error.response.data);
                alert(JSON.stringify(error.response.data));
            } else {
                console.log("NO error.response — likely network-level failure");
                alert(error.message);
            }

        } finally {

            console.log("FINALLY BLOCK — setting loading to false");

            setLoading(false);

        }
    }

    return (
        <div style={{
            background: "linear-gradient(135deg, #1a2332 0%, #1e293b 100%)",
            border: "2px dashed rgba(51, 65, 85, 0.5)",
            borderRadius: "16px",
            padding: "40px",
            textAlign: "center",
            cursor: "pointer",
            transition: "all 0.2s ease",
            marginBottom: "24px",
            position: "relative",
        }}>
            <input
                type="file"
                accept=".csv,.xlsx"
                onChange={upload}
                style={{
                    position: "absolute",
                    inset: 0,
                    opacity: 0,
                    cursor: "pointer",
                }}
            />

            {loading ? (
                <div>
                    <div style={{
                        width: "40px",
                        height: "40px",
                        border: "3px solid rgba(59, 130, 246, 0.2)",
                        borderTop: "3px solid #3b82f6",
                        borderRadius: "50%",
                        margin: "0 auto 16px",
                        animation: "spin 0.8s linear infinite",
                    }} />
                    <p style={{
                        color: "#94a3b8",
                        fontSize: "0.95rem",
                        fontWeight: 500,
                        margin: 0,
                    }}>
                        Processing dataset...
                    </p>
                    <p style={{
                        color: "#64748b",
                        fontSize: "0.75rem",
                        marginTop: "6px",
                    }}>
                        Asterion is analyzing your business data
                    </p>
                </div>
            ) : (
                <div>
                    <div style={{
                        fontSize: "2.5rem",
                        marginBottom: "12px",
                    }}>
                        📊
                    </div>
                    <p style={{
                        color: "#e2e8f0",
                        fontSize: "1rem",
                        fontWeight: 600,
                        margin: "0 0 6px 0",
                    }}>
                        Upload Your Business Data
                    </p>
                    <p style={{
                        color: "#64748b",
                        fontSize: "0.8rem",
                        margin: 0,
                    }}>
                        CSV or Excel • Asterion will analyze, reason, and explain
                    </p>
                </div>
            )}
        </div>
    );
}

export default UploadDataset;