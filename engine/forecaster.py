"""
GridMind — XGBoost Demand Forecaster
Trains on zone-level 15-minute aggregated data.
Falls back to statistical model if XGBoost unavailable.
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder

try:
    import xgboost as xgb
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False


class DemandForecaster:
    def __init__(self):
        self.model        = None
        self.le_zone      = LabelEncoder()
        self.trained      = False
        self.feature_cols = [
            "hour", "day_of_week", "month", "is_weekend",
            "zone_enc", "lag_1h", "lag_24h", "lag_7d", "rolling_3h_mean"
        ]

    def _build_features(self, df: pd.DataFrame) -> pd.DataFrame:
        agg = df.groupby(
            ["timestamp", "zone", "hour", "day_of_week", "month", "is_weekend"]
        ).agg(total_kwh=("consumption_kwh", "sum")).reset_index()

        agg = agg.sort_values(["zone", "timestamp"])
        agg["lag_1h"]           = agg.groupby("zone")["total_kwh"].shift(4)
        agg["lag_24h"]          = agg.groupby("zone")["total_kwh"].shift(96)
        agg["lag_7d"]           = agg.groupby("zone")["total_kwh"].shift(672)
        agg["rolling_3h_mean"]  = agg.groupby("zone")["total_kwh"].transform(
            lambda x: x.rolling(12, min_periods=1).mean()
        )
        agg.dropna(inplace=True)
        return agg

    def train(self, df: pd.DataFrame):
        try:
            agg = self._build_features(df)
            agg["zone_enc"] = self.le_zone.fit_transform(agg["zone"])
            X = agg[self.feature_cols]
            y = agg["total_kwh"]
            if XGB_AVAILABLE:
                self.model = xgb.XGBRegressor(
                    n_estimators=200, learning_rate=0.05, max_depth=6,
                    subsample=0.8, colsample_bytree=0.8,
                    objective="reg:squarederror", random_state=42, n_jobs=-1
                )
                self.model.fit(X, y)
            else:
                self._zone_hour_means = agg.groupby(["zone", "hour"])["total_kwh"].mean()
            self.trained = True
        except Exception as e:
            print(f"[Forecaster] Train error: {e}")
            self.trained = False

    def predict_next_24h(self, df: pd.DataFrame) -> pd.DataFrame:
        try:
            if not self.trained:
                return self._fallback()
            agg = self._build_features(df)
            predictions = []
            for h in range(24):
                if XGB_AVAILABLE and self.model:
                    row = agg.iloc[-1].copy()
                    row["hour"]     = h
                    row["zone_enc"] = 0
                    X_pred = pd.DataFrame([row[self.feature_cols].values], columns=self.feature_cols)
                    pred_kwh = float(self.model.predict(X_pred)[0])
                else:
                    pred_kwh = float(agg.groupby("hour")["total_kwh"].mean().get(h, 50.0))
                predictions.append({"hour": h, "predicted_mw": round(pred_kwh * 4 * 9, 1)})
            return pd.DataFrame(predictions)
        except Exception as e:
            print(f"[Forecaster] Predict error: {e}")
            return self._fallback()

    def _fallback(self) -> pd.DataFrame:
        profile = [
            640, 580, 520, 490, 470, 530, 680, 820, 950, 990, 1020, 1000,
            960, 980, 1010, 1050, 1080, 1120, 1200, 1280, 1380, 1420, 1350, 1180
        ]
        return pd.DataFrame({"hour": list(range(24)), "predicted_mw": profile})