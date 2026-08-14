import { useState } from "react";
import api from "../api/asterion";

type Props = {
    datasetId: string | null;
};

type QuestionAnswer = {
    question: string;
    answer: string;
    evidence: Array<{
        evidence_type: string;
        description: string;
        source: string;
        confidence: number;
        is_heuristic: boolean;
    }>;
    confidence: number;
    limitations: string[];
    capability_used: string;
};

function QuestionAnswering({ datasetId }: Props) {

    const [question, setQuestion] = useState("");
    const [answer, setAnswer] = useState<QuestionAnswer | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    async function askQuestion(e: React.FormEvent) {
        e.preventDefault();

        if (!question.trim() || !datasetId) {
            return;
        }

        setLoading(true);
        setError(null);
        setAnswer(null);

        try {
            const response = await api.post<QuestionAnswer>(
                "/questions/",
                {
                    dataset_filename: `${datasetId}.csv`,
                    question: question.trim()
                }
            );

            setAnswer(response.data);

        } catch (err: any) {

            setError(
                err.response?.data?.detail ||
                err.message ||
                "Failed to get answer."
            );

        } finally {

            setLoading(false);

        }
    }

    if (!datasetId) {
        return null;
    }

    return (
        <div
            style={{
                background: "#1e293b",
                borderRadius: "14px",
                padding: "25px",
                marginBottom: "20px"
            }}
        >
            <h2>Ask a Question</h2>

            <p
                style={{
                    marginTop: "10px",
                    color: "#94a3b8",
                    fontSize: "0.95rem"
                }}
            >
                Ask natural-language questions about your dataset.
                Answers are derived from actual data and analysis.
            </p>

            <form
                onSubmit={askQuestion}
                style={{
                    marginTop: "20px",
                    display: "flex",
                    gap: "10px"
                }}
            >
                <input
                    type="text"
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    placeholder="e.g., Why did revenue decline? Which factors are most associated with profit?"
                    style={{
                        flex: 1,
                        padding: "12px 16px",
                        borderRadius: "8px",
                        border: "1px solid #334155",
                        background: "#0f172a",
                        color: "white",
                        fontSize: "1rem"
                    }}
                />

                <button
                    type="submit"
                    disabled={loading || !question.trim()}
                    style={{
                        padding: "12px 24px",
                        borderRadius: "8px",
                        border: "none",
                        background: loading || !question.trim()
                            ? "#475569"
                            : "#3b82f6",
                        color: "white",
                        cursor: loading || !question.trim()
                            ? "not-allowed"
                            : "pointer",
                        fontSize: "1rem"
                    }}
                >
                    {loading ? "Analyzing..." : "Ask"}
                </button>
            </form>

            {error && (
                <div
                    style={{
                        marginTop: "15px",
                        padding: "12px",
                        background: "#7f1d1d33",
                        border: "1px solid #991b1b",
                        borderRadius: "8px",
                        color: "#fca5a5"
                    }}
                >
                    {error}
                </div>
            )}

            {answer && (
                <div
                    style={{
                        marginTop: "20px",
                        background: "#0f172a",
                        borderRadius: "12px",
                        padding: "20px",
                        border: "1px solid #334155"
                    }}
                >
                    <div
                        style={{
                            display: "flex",
                            justifyContent: "space-between",
                            alignItems: "center",
                            marginBottom: "15px"
                        }}
                    >
                        <h3 style={{ margin: 0 }}>Answer</h3>

                        <div style={{ display: "flex", gap: "8px" }}>
                            <span
                                style={{
                                    background: answer.confidence >= 0.7 ? "#05966933" : "#d9770633",
                                    color: answer.confidence >= 0.7 ? "#34d399" : "#fbbf24",
                                    padding: "4px 12px",
                                    borderRadius: "20px",
                                    fontSize: "0.8rem"
                                }}
                            >
                                {Math.round(answer.confidence * 100)}% confidence
                            </span>

                            <span
                                style={{
                                    background: "#334155",
                                    color: "#94a3b8",
                                    padding: "4px 12px",
                                    borderRadius: "20px",
                                    fontSize: "0.8rem"
                                }}
                            >
                                {answer.capability_used}
                            </span>
                        </div>
                    </div>

                    <p
                        style={{
                            color: "#e2e8f0",
                            lineHeight: "1.8",
                            whiteSpace: "pre-wrap"
                        }}
                    >
                        {answer.answer}
                    </p>

                    {answer.limitations.length > 0 && (
                        <div style={{ marginTop: "15px" }}>
                            <h4
                                style={{
                                    color: "#fbbf24",
                                    marginBottom: "8px",
                                    fontSize: "0.9rem"
                                }}
                            >
                                Limitations
                            </h4>
                            <ul style={{ color: "#cbd5e1", paddingLeft: "20px" }}>
                                {answer.limitations.map((limitation, index) => (
                                    <li key={index} style={{ marginBottom: "4px" }}>
                                        {limitation}
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}

                    {answer.evidence.length > 0 && (
                        <div style={{ marginTop: "15px" }}>
                            <h4
                                style={{
                                    color: "#94a3b8",
                                    marginBottom: "10px",
                                    fontSize: "0.9rem"
                                }}
                            >
                                Evidence ({answer.evidence.length} items)
                            </h4>
                            <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                                {answer.evidence.map((evidence, index) => (
                                    <div
                                        key={index}
                                        style={{
                                            background: "#1e293b",
                                            borderRadius: "8px",
                                            padding: "12px",
                                            border: "1px solid #334155"
                                        }}
                                    >
                                        <div
                                            style={{
                                                display: "flex",
                                                justifyContent: "space-between",
                                                alignItems: "center",
                                                marginBottom: "5px"
                                            }}
                                        >
                                            <span
                                                style={{
                                                    background: "#334155",
                                                    color: "#94a3b8",
                                                    padding: "2px 8px",
                                                    borderRadius: "4px",
                                                    fontSize: "0.75rem"
                                                }}
                                            >
                                                {evidence.evidence_type.replace(/_/g, " ")}
                                            </span>
                                            {evidence.is_heuristic && (
                                                <span
                                                    style={{
                                                        background: "#f43f5e33",
                                                        color: "#fda4af",
                                                        padding: "2px 8px",
                                                        borderRadius: "4px",
                                                        fontSize: "0.75rem"
                                                    }}
                                                >
                                                    Heuristic
                                                </span>
                                            )}
                                        </div>
                                        <p
                                            style={{
                                                color: "#cbd5e1",
                                                fontSize: "0.85rem",
                                                marginBottom: "4px"
                                            }}
                                        >
                                            {evidence.description}
                                        </p>
                                        <p
                                            style={{
                                                color: "#64748b",
                                                fontSize: "0.75rem"
                                            }}
                                        >
                                            Source: {evidence.source}
                                        </p>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}

export default QuestionAnswering;
