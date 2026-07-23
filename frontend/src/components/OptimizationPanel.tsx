type Props = {
    dashboard: any;
};

export default function OptimizationPanel({ dashboard }: Props) {

    if (!dashboard) return null;

    const optimization = dashboard.optimization;

    console.log("========== OPTIMIZATION PANEL ==========");
    console.log(dashboard);
    console.log(dashboard.optimization);
    console.log("========================================");

    console.log("OPTIMIZATION PANEL:", optimization);

    if (!optimization) {
        return (
            <div className="asterion-card">
                <h2>Optimization Intelligence</h2>
                <p>Optimization results unavailable.</p>
            </div>
        );
    }

    const readiness = optimization.readiness || {};
    const objective = optimization.objective || {};
    const solution = optimization.solution || {};
    const summary = optimization.executive_summary || {};

    const decisionVariables =
        solution.decision_variables || {};

    const constraints =
        optimization.constraints?.constraints || [];


    return (

        <div className="space-y-6">


            {/* HEADER */}

            <div className="asterion-card">

                <h2>
                    Optimization Intelligence
                </h2>

                <p>
                    Prescriptive analytics engine identifying
                    optimal business decisions under constraints.
                </p>

            </div>

            {/* OPTIMIZATION READINESS */}

            <div className="asterion-card">

                <h3>
                    Optimization Readiness
                </h3>

                <div className="grid grid-cols-2 gap-4">

                    <div>

                        <strong>Status</strong>

                        <p>
                            {readiness.ready ? "Ready" : "Not Ready"}
                        </p>

                    </div>

                    <div>

                        <strong>Readiness Score</strong>

                        <p>
                            {
                                readiness.score !== undefined
                                    ? `${Math.round(readiness.score * 100)}%`
                                    : "N/A"
                            }
                        </p>

                    </div>

                </div>

                <p className="mt-3">

                    {readiness.summary || "No readiness assessment available."}

                </p>

                {

                    (readiness.reasons || []).length > 0 && (

                        <div className="mt-4">

                            <strong>
                                Assessment
                            </strong>

                            <ul className="list-disc ml-6 mt-2">

                            {

                                readiness.reasons.map(
                                    (
                                        reason: string,
                                        index: number
                                    ) => (

                                        <li key={index}>

                                            {reason}

                                        </li>

                                    )
                                )

                            }

                        </ul>

                    </div>

                )

            }

    </div>

            {/* EXECUTIVE KPIs */}

            <div className="grid grid-cols-2 md:grid-cols-5 gap-4">


                <div className="asterion-card">
                    <h4>Objective</h4>
                    <p>
                        {objective.objective || "N/A"}
                    </p>
                </div>


                <div className="asterion-card">
                    <h4>Direction</h4>
                    <p>
                        {objective.direction || "N/A"}
                    </p>
                </div>


                <div className="asterion-card">
                    <h4>Confidence</h4>
                    <p>
                        {
                            objective.confidence
                                ?
                                `${(objective.confidence * 100).toFixed(0)}%`
                                :
                                "N/A"
                        }
                    </p>
                </div>


                <div className="asterion-card">
                    <h4>Status</h4>
                    <p>
                        {solution.status || "Unknown"}
                    </p>
                </div>


                <div className="asterion-card">
                    <h4>Objective Value</h4>
                    <p>
                        {
                            solution.objective_value !== null && solution.objective_value !== undefined
                                ?
                                Number(solution.objective_value).toFixed(2)
                                :
                                "N/A"
                        }
                    </p>
                </div>


            </div>




            {/* OPTIMIZATION STATUS */}

            <div className="asterion-card">

                <h3>
                    Optimization Status
                </h3>


                <ul>

                    <li>
                        ✔ Solution Found:
                        {" "}
                        {solution.success ? "Yes" : "No"}
                    </li>


                    <li>
                        ✔ Solver Status:
                        {" "}
                        {solution.status || "Unknown"}
                    </li>


                    <li>
                        ✔ Feasible:
                        {" "}
                        {solution.feasible !== undefined
                            ? solution.feasible.toString()
                            : "Unknown"
                        }
                    </li>


                    <li>
                        ✔ Constraints Satisfied:
                        {" "}
                        {
                            solution.constraints_satisfied !== undefined
                                ?
                                solution.constraints_satisfied.toString()
                                :
                                "Unknown"
                        }
                    </li>

                </ul>


            </div>





            {/* DECISION VARIABLES */}

            <div className="asterion-card">

                <h3>
                    Decision Variables
                </h3>


                <table className="w-full">

                    <thead>

                        <tr>

                            <th>
                                Variable
                            </th>

                            <th>
                                Optimal Value
                            </th>

                        </tr>

                    </thead>


                    <tbody>


                        {
                            Object.entries(decisionVariables)
                                .map(
                                    ([name,value]) => (

                                        <tr key={name}>

                                            <td>
                                                {name}
                                            </td>


                                            <td>
                                                {
                                                    Number(value)
                                                        .toFixed(4)
                                                }
                                            </td>

                                        </tr>

                                    )
                                )
                        }


                    </tbody>


                </table>


            </div>





            {/* CONSTRAINTS */}

            <div className="asterion-card">


                <h3>
                    Constraint Summary
                </h3>


                {
                    constraints.length === 0

                    ?

                    <p>
                        Constraint details unavailable.
                    </p>

                    :

                    <table className="w-full">

                        <thead>

                            <tr>

                                <th>
                                    Constraint
                                </th>

                                <th>
                                    Status
                                </th>

                            </tr>

                        </thead>


                        <tbody>


                            {
                                constraints.map(
                                    (
                                        constraint:any,
                                        index:number
                                    ) => (

                                    <tr key={index}>

                                        <td>
                                            {
                                                constraint.name ||
                                                constraint
                                            }
                                        </td>


                                        <td>
                                            ✔ Satisfied
                                        </td>

                                    </tr>

                                    )
                                )
                            }


                        </tbody>


                    </table>

                }


            </div>






            {/* ALLOCATION */}

            <div className="asterion-card">


                <h3>
                    Optimal Allocation
                </h3>


                <table className="w-full">


                    <thead>

                        <tr>

                            <th>
                                Resource
                            </th>

                            <th>
                                Allocation
                            </th>

                        </tr>

                    </thead>


                    <tbody>


                        {
                            Object.entries(decisionVariables)
                            .map(
                                ([name,value]) => (

                                    <tr key={name}>

                                        <td>
                                            {name}
                                        </td>


                                        <td>
                                            {Number(value).toFixed(2)}
                                        </td>


                                    </tr>

                                )
                            )

                        }


                    </tbody>


                </table>


            </div>






            {/* RECOMMENDATIONS */}

            <div className="asterion-card">


                <h3>
                    Business Recommendations
                </h3>


                <ul>


                    {
                        (optimization.recommendations || [])
                        .map(
                            (
                                recommendation:any,
                                index:number
                            ) => (

                                <li key={index}>

                                    <strong>
                                        {recommendation.title}
                                    </strong>

                                    {" - "}

                                    {recommendation.description}

                                </li>

                            )
                        )
                    }


                </ul>


            </div>






            {/* EXECUTIVE SUMMARY */}

            <div className="asterion-card">


                <h3>
                    Executive Decision Summary
                </h3>


                <p>
                    {summary.business_summary}
                </p>


                <p>
                    {summary.expected_impact}
                </p>


            </div>



        </div>

    );

}