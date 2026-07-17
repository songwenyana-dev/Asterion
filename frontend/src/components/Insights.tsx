type Props = {
    dashboard: any;
};

function Insights({ dashboard }: Props) {

    const insights = dashboard?.insights;

    return (
        <div
            style={{
                background: "#1e293b",
                borderRadius: "14px",
                padding: "25px",
                marginBottom: "20px"
            }}
        >
            <h2>Insights</h2>

            {!insights ? (
                <p
                    style={{
                        marginTop: "15px"
                    }}
                >
                    Waiting for analysis...
                </p>
            ) : (
                <pre
                    style={{
                        marginTop: "20px",
                        whiteSpace: "pre-wrap",
                        fontSize: "15px",
                        lineHeight: "1.7"
                    }}
                >
                    {JSON.stringify(insights, null, 2)}
                </pre>
            )}
        </div>
    );
}

export default Insights;