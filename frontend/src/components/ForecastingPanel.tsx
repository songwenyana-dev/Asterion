import type { DashboardSchema } from "../types/dashboard";

type Props = {
    dashboard: DashboardSchema | null;
};

export default function ForecastingPanel(
    {
        dashboard
    }: Props
) {

    if (!dashboard) return null;

    const forecast = dashboard.forecasting;

    if (!forecast.available) {

        return (

            <div>

                <h2>Forecasting</h2>

                <p>
                    {forecast.reason}
                </p>

            </div>

        );

    }

    return (

        <div>

            <h2>
                Forecasting
            </h2>

            <table>

                <tbody>

                    <tr>
                        <td>Method</td>
                        <td>{forecast.method}</td>
                    </tr>

                    <tr>
                        <td>Target</td>
                        <td>{forecast.target}</td>
                    </tr>

                    <tr>
                        <td>Forecast Horizon</td>
                        <td>{forecast.forecast_periods}</td>
                    </tr>

                </tbody>

            </table>

            <br />

            <table>

                <thead>

                    <tr>

                        <th>Period</th>

                        <th>Prediction</th>

                    </tr>

                </thead>

                <tbody>

                    {forecast.forecast.map(
                        (item: any) => (

                            <tr
                                key={item.period}
                            >

                                <td>
                                    {item.period}
                                </td>

                                <td>
                                    {item.prediction}
                                </td>

                            </tr>

                        )
                    )}

                </tbody>

            </table>

        </div>

    );

}