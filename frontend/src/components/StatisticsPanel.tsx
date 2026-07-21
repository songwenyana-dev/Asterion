interface Props {
    dashboard: any;
}


function StatisticsPanel({ dashboard }: Props) {


    console.log(
        "STATISTICS PANEL DASHBOARD:",
        dashboard
    );


    if (!dashboard) {

        return null;

    }


    /*
        Supports both structures:

        1.
        dashboard.statistics

        2.
        dashboard.dashboard.statistics

        This helps us debug backend/frontend mismatch.
    */

    const statistics =
        dashboard.statistics ||
        dashboard.dashboard?.statistics;



    if (!statistics) {

        return (

            <div
                style={{
                    marginTop: "30px",
                    padding: "25px",
                    background: "#111827",
                    borderRadius: "12px"
                }}
            >

                <h2>
                    Statistical Intelligence
                </h2>


                <p>
                    Waiting for statistical analysis...
                </p>


            </div>

        );

    }



    return (

        <div
            style={{
                marginTop: "30px",
                padding: "25px",
                background: "#111827",
                borderRadius: "12px"
            }}
        >


            <h2>
                Statistical Intelligence
            </h2>



            <h3>
                Numeric Analysis
            </h3>



            {
                Object.entries(
                    statistics.numeric_columns || {}
                )
                .map(
                    (
                        [column, data]: any
                    ) => (


                        <div
                            key={column}
                            style={{
                                marginBottom:"20px",
                                padding:"15px",
                                background:"#1f2937",
                                borderRadius:"10px"
                            }}
                        >


                            <h4>
                                {column}
                            </h4>


                            <p>
                                Count: {data.count}
                            </p>


                            <p>
                                Mean: {data.mean}
                            </p>


                            <p>
                                Median: {data.median}
                            </p>


                            <p>
                                Minimum: {data.minimum}
                            </p>


                            <p>
                                Maximum: {data.maximum}
                            </p>


                            <p>
                                Variance: {data.variance}
                            </p>


                            <p>
                                Standard Deviation:
                                {" "}
                                {data.standard_deviation}
                            </p>


                            <p>
                                Outliers:
                                {" "}
                                {data.outlier_count}
                            </p>


                        </div>


                    )

                )

            }



            <h3>
                Categorical Analysis
            </h3>



            {
                Object.entries(
                    statistics.categorical_columns || {}
                )
                .map(
                    (
                        [column, data]: any
                    ) => (


                        <div
                            key={column}
                            style={{
                                marginBottom:"20px",
                                padding:"15px",
                                background:"#1f2937",
                                borderRadius:"10px"
                            }}
                        >


                            <h4>
                                {column}
                            </h4>


                            <p>
                                Count:
                                {" "}
                                {data.count}
                            </p>


                            <p>
                                Unique Values:
                                {" "}
                                {data.unique_values}
                            </p>


                            <p>
                                Most Common:
                                {" "}
                                {data.most_common}
                            </p>


                            <p>
                                Cardinality:
                                {" "}
                                {data.cardinality}
                            </p>


                        </div>


                    )

                )

            }



        </div>

    );

}


export default StatisticsPanel;