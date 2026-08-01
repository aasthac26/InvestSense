import {
  ComposedChart, Line, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, ReferenceDot,
} from "recharts";

/**
 * Renders price (line) + volume (bars) over time, with anomaly days
 * marked as reference dots on the price line. Not a true OHLC candlestick
 * (that needs custom SVG rendering per-bar) - this is a scoped-down but
 * functional chart that still shows trend + volume + anomalies clearly.
 */
function CandlestickChart({ chartData, anomalyDates }) {
  const anomalySet = new Set(anomalyDates);

  const data = chartData.map((d) => ({
    date: d.datetime,
    close: d.close,
    volume: d.volume,
    isAnomaly: anomalySet.has(d.datetime),
  }));

  return (
    <div className="chart-container">
      <ResponsiveContainer width="100%" height={300}>
        <ComposedChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#2a2e37" />
          <XAxis dataKey="date" tick={{ fontSize: 11, fill: "#9aa0ac" }} minTickGap={30} />
          <YAxis yAxisId="price" tick={{ fontSize: 11, fill: "#9aa0ac" }} domain={["auto", "auto"]} />
          <YAxis yAxisId="volume" orientation="right" tick={{ fontSize: 11, fill: "#9aa0ac" }} />
          <Tooltip
            contentStyle={{ background: "#171a21", border: "1px solid #2a2e37", borderRadius: 8 }}
          />
          <Bar yAxisId="volume" dataKey="volume" fill="#2a2e37" opacity={0.5} />
          <Line yAxisId="price" type="monotone" dataKey="close" stroke="#5b6cff" strokeWidth={2} dot={false} />
          {data
            .filter((d) => d.isAnomaly)
            .map((d) => (
              <ReferenceDot
                key={d.date}
                yAxisId="price"
                x={d.date}
                y={d.close}
                r={5}
                fill="#f87171"
                stroke="#0f1117"
              />
            ))}
        </ComposedChart>
      </ResponsiveContainer>
      <p className="chart-legend">
        <span className="legend-dot" /> Anomalous trading days flagged by the model
      </p>
    </div>
  );
}

export default CandlestickChart;