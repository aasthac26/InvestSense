"""
insight_generator.py

Takes the price data, indicators, and flagged anomalies, and generates a
plain-English summary via LLM (Groq/LLaMA). This is what makes the
technical output accessible - turning "bb_percent_b: 1.12, rsi: 78" into
something a non-technical reader can actually use.
"""

from typing import Any, Dict
import pandas as pd
from core.llm_client import LLMClient


class InsightGenerator:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def generate(self, symbol: str, df: pd.DataFrame, features: pd.DataFrame,
                 anomaly_results: pd.DataFrame) -> Dict[str, Any]:
        """
        Generates a plain-English summary of recent price action and any
        flagged anomalies. Uses the last 90 days - matching the chart_data
        window returned by the /analyze endpoint - so the insight text and
        the anomaly markers on the chart always describe the same period.
        """
        recent_df = df.tail(90)
        recent_features = features.tail(90)
        recent_anomalies = anomaly_results.tail(90)

        anomaly_dates = recent_anomalies[recent_anomalies["is_anomaly"]].index.tolist()
        anomaly_dates_str = [d.strftime("%Y-%m-%d") for d in anomaly_dates]

        latest_close = recent_df["close"].iloc[-1]
        period_start_close = recent_df["close"].iloc[0]
        pct_change = ((latest_close - period_start_close) / period_start_close) * 100

        latest_rsi = recent_features["rsi"].iloc[-1]

        system_prompt = (
            "You are a financial data analyst assistant. Given price data, "
            "technical indicators, and flagged anomalous trading days, write "
            "a concise, plain-English summary a non-technical reader could "
            "understand. Be factual and specific - reference actual numbers "
            "and dates provided. Do not give investment advice or predictions."
        )

        user_prompt = f"""
Summarize recent trading activity for {symbol} as a JSON object with exactly
this shape:

{{
  "summary": "2-3 sentence plain-English summary of the 90-day trend",
  "trend_direction": "one of: upward, downward, sideways, volatile",
  "anomaly_explanation": "1-2 sentences explaining what the flagged anomalous days might indicate, or 'No unusual trading days detected in this period' if none",
  "key_observation": "one specific, notable data point worth highlighting"
}}

Data for the last 90 trading days:
- Price change: {pct_change:.2f}% (from {period_start_close:.2f} to {latest_close:.2f})
- Current RSI: {latest_rsi:.1f}
- Anomalous days flagged by the model: {anomaly_dates_str if anomaly_dates_str else "None"}
- Total trading days in this window: {len(recent_df)}
"""

        return self.llm.complete_json(system_prompt, user_prompt, max_tokens=600)