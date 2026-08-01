"""
evaluator.py

Validates the anomaly detector against a simple baseline (z-score
thresholding on daily returns) instead of just trusting Isolation Forest's
output blindly. This is the piece that turns "I used Isolation Forest"
into a defensible claim: we can show WHY it's a better choice than a naive
approach, with actual numbers.
"""

import pandas as pd
import numpy as np


def zscore_baseline_anomalies(df: pd.DataFrame, threshold: float = 2.5) -> pd.Series:
    """
    Simple baseline: flag a day as anomalous if its daily return is more
    than `threshold` standard deviations from the mean. This only looks at
    ONE feature (price return), unlike Isolation Forest which considers
    RSI, MACD, Bollinger position, and volume together.
    """
    daily_return = df["close"].pct_change()
    z_scores = (daily_return - daily_return.mean()) / daily_return.std()
    return z_scores.abs() > threshold


def compare_detectors(baseline_flags: pd.Series, model_flags: pd.Series) -> dict:
    """
    Compares the Isolation Forest's flagged anomalies against the z-score
    baseline on the same date range. Reports:
    - how many days each method flagged
    - overlap (days both methods agree are anomalous)
    - days ONLY the model caught (its added value over the baseline)
    - days ONLY the baseline caught (what the model might be missing)

    This is the evidence for "why Isolation Forest over a simpler method"
    in an interview - concrete numbers, not just "it seemed better."
    """
    common_index = baseline_flags.index.intersection(model_flags.index)
    baseline_aligned = baseline_flags.loc[common_index]
    model_aligned = model_flags.loc[common_index]

    both_flagged = (baseline_aligned & model_aligned).sum()
    only_model = (model_aligned & ~baseline_aligned).sum()
    only_baseline = (baseline_aligned & ~model_aligned).sum()

    return {
        "total_days_evaluated": len(common_index),
        "baseline_flagged_count": int(baseline_aligned.sum()),
        "model_flagged_count": int(model_aligned.sum()),
        "agreement_count": int(both_flagged),
        "model_only_count": int(only_model),
        "baseline_only_count": int(only_baseline),
        "agreement_rate": round(float(both_flagged) / max(model_aligned.sum(), 1), 3),
    }