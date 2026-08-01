"""
anomaly_detector.py

Trains an Isolation Forest on the engineered feature set to flag unusual
trading days (anomalies). Isolation Forest is well-suited here because it
doesn't assume a specific distribution and handles multivariate outliers
(e.g. a day that's only unusual when you look at RSI + volume together,
not either alone) better than simple per-feature thresholding.
"""

import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


class AnomalyDetector:
    def __init__(self, contamination: float = 0.05, random_state: int = 42):
        """
        contamination: expected proportion of anomalies in the data.
        0.05 means we expect ~5% of days to be flagged as unusual - a
        reasonable starting assumption for daily market data, tunable
        based on backtest results (see evaluator.py).
        """
        self.contamination = contamination
        self.scaler = StandardScaler()
        self.model = IsolationForest(
            contamination=contamination,
            random_state=random_state,
            n_estimators=200,
        )
        self._is_fitted = False

    def fit(self, features: pd.DataFrame):
        """
        Fits the model on the engineered feature set. Features are scaled
        first since Isolation Forest's splits are sensitive to feature
        magnitude differences (RSI is 0-100, daily_return is a small
        fraction - without scaling, RSI would dominate splits).
        """
        scaled = self.scaler.fit_transform(features)
        self.model.fit(scaled)
        self._is_fitted = True
        return self

    def score(self, features: pd.DataFrame) -> pd.DataFrame:
        """
        Returns a DataFrame with the original index, an anomaly_score
        (lower = more anomalous, this is Isolation Forest's raw convention),
        and a boolean is_anomaly flag.
        """
        if not self._is_fitted:
            raise RuntimeError("Model must be fit() before scoring")

        scaled = self.scaler.transform(features)
        raw_scores = self.model.decision_function(scaled)  # higher = more normal
        predictions = self.model.predict(scaled)  # -1 = anomaly, 1 = normal

        return pd.DataFrame({
            "anomaly_score": raw_scores,
            "is_anomaly": predictions == -1,
        }, index=features.index)

    def fit_and_score(self, features: pd.DataFrame) -> pd.DataFrame:
        """Convenience method for the common case: fit and score on the same data."""
        self.fit(features)
        return self.score(features)