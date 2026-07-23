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