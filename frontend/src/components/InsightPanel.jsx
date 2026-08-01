function trendColor(direction) {
  if (direction === "upward") return "trend-up";
  if (direction === "downward") return "trend-down";
  if (direction === "volatile") return "trend-volatile";
  return "trend-sideways";
}

function InsightPanel({ insights, modelValidation, allTimeAnomalyCount }) {
  const { summary, trend_direction, anomaly_explanation, key_observation } = insights;

  return (
    <div className="card">
      <h3>AI Insights</h3>

      <div className={`trend-badge ${trendColor(trend_direction)}`}>{trend_direction}</div>

      <p className="insight-summary">{summary}</p>

      <div className="insight-section">
        <h4>Anomaly Detection</h4>
        <p>{anomaly_explanation}</p>
        <p className="insight-meta">{allTimeAnomalyCount} anomalous days flagged across full history</p>
      </div>

      <div className="insight-section">
        <h4>Key Observation</h4>
        <p>{key_observation}</p>
      </div>

      <details className="model-validation-details">
        <summary>Model Validation (Isolation Forest vs. z-score baseline)</summary>
        <div className="validation-grid">
          <div><span className="label">Days evaluated:</span> {modelValidation.total_days_evaluated}</div>
          <div><span className="label">Model flagged:</span> {modelValidation.model_flagged_count}</div>
          <div><span className="label">Baseline flagged:</span> {modelValidation.baseline_flagged_count}</div>
          <div><span className="label">Agreement:</span> {modelValidation.agreement_count} days</div>
          <div><span className="label">Model-only catches:</span> {modelValidation.model_only_count}</div>
          <div><span className="label">Agreement rate:</span> {(modelValidation.agreement_rate * 100).toFixed(0)}%</div>
        </div>
      </details>
    </div>
  );
}

export default InsightPanel;