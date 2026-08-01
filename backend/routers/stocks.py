"""
stocks.py

Main router tying the whole pipeline together: fetch data -> engineer
features -> detect anomalies -> validate against baseline -> generate
insights. This is the core "analyze" flow of the app.
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
import pandas as pd

from core.database import get_db
from core.llm_client import LLMClient
from data.market_data_client import MarketDataClient
from data.models import PriceHistory
from features.indicators import build_feature_set
from ml.anomaly_detector import AnomalyDetector
from ml.evaluator import zscore_baseline_anomalies, compare_detectors
from insights.insight_generator import InsightGenerator

router = APIRouter(prefix="/stocks", tags=["stocks"])

_market_client = MarketDataClient()
_llm = LLMClient()
_insight_generator = InsightGenerator(_llm)

@router.get("/search")
def search_symbols(query: str):
    """
    Powers the frontend autocomplete - takes a partial company name or
    symbol and returns matching tickers with exchange info.
    """
    if not query or len(query.strip()) < 1:
        return {"results": []}

    try:
        results = _market_client.search_symbol(query.strip())
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Symbol search failed: {e}")

    return {"results": results}
def _cache_price_data(db: Session, symbol: str, df: pd.DataFrame):
    for date, row in df.iterrows():
        stmt = insert(PriceHistory).values(
            symbol=symbol, date=date,
            open=float(row["open"]), high=float(row["high"]),
            low=float(row["low"]), close=float(row["close"]),
            volume=float(row["volume"]),
        ).on_conflict_do_nothing(index_elements=["symbol", "date"])
        db.execute(stmt)
    db.commit()


@router.get("/{symbol}/analyze")
def analyze_stock(symbol: str, exchange: str = None, db: Session = Depends(get_db)):
    """
    Full pipeline: fetch OHLCV -> build features -> detect anomalies ->
    validate against baseline -> generate AI insights. Returns everything
    the frontend needs to render the chart, table, and insight panel.
    """
    symbol = symbol.upper()

    try:
        df = _market_client.get_daily_ohlcv(symbol, exchange=exchange)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Market data fetch failed: {e}")

    _cache_price_data(db, symbol, df)

    features = build_feature_set(df)
    if len(features) < 30:
        raise HTTPException(
            status_code=422,
            detail="Not enough data to compute reliable indicators (need 30+ days)"
        )

    detector = AnomalyDetector(contamination=0.05)
    anomaly_results = detector.fit_and_score(features)

    # Validate against baseline - this is the evaluation rigor piece
    baseline_flags = zscore_baseline_anomalies(df.loc[features.index])
    comparison = compare_detectors(baseline_flags, anomaly_results["is_anomaly"])

    insights = _insight_generator.generate(symbol, df, features, anomaly_results)

    # Build chart-ready price data (last 90 days, keep payload reasonable)
    chart_data = df.tail(90).reset_index()
    chart_data["datetime"] = chart_data["datetime"].dt.strftime("%Y-%m-%d")

    latest = df.iloc[-1]
    previous = df.iloc[-2]
    change = latest["close"] - previous["close"]
    pct_change = (change / previous["close"]) * 100

    # Scope anomaly_dates to the same 90-day window as chart_data, so the
    # frontend can mark anomalies directly on the visible chart without
    # date-range mismatches.
    recent_anomalies_window = anomaly_results.tail(90)
    recent_anomaly_dates = [
        d.strftime("%Y-%m-%d")
        for d in recent_anomalies_window[recent_anomalies_window["is_anomaly"]].index
    ]

    return {
        "symbol": symbol,
        "exchange": exchange,
        "latest_price": round(float(latest["close"]), 2),
        "change": round(float(change), 2),
        "pct_change": round(float(pct_change), 2),
        "chart_data": chart_data.to_dict(orient="records"),
        "anomaly_dates": recent_anomaly_dates,
        "all_time_anomaly_count": int(anomaly_results["is_anomaly"].sum()),
        "model_validation": comparison,
        "insights": insights,
    }