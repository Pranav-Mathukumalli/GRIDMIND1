"""
GridMind — Synthetic Smart Meter Data Generator
Generates 90 days of realistic 15-minute interval readings
for 50 meters across 9 Bangalore zones, with theft injected.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

ZONES = [
    "Koramangala", "BTM Layout", "Indiranagar", "Whitefield",
    "Jayanagar", "Hebbal", "Malleswaram", "Electronic City", "Yelahanka"
]

ZONE_BASE_LOAD = {
    "Koramangala": 8.5,  "BTM Layout": 7.8,    "Indiranagar": 6.9,
    "Whitefield":  5.2,  "Jayanagar":  6.1,    "Hebbal":      4.3,
    "Malleswaram": 5.7,  "Electronic City": 7.1, "Yelahanka":  4.8
}

KA_HOLIDAYS = {
    "2024-10-02": 1.34,
    "2024-11-01": 1.18,
    "2024-01-26": 1.12,
    "2024-08-15": 1.15,
}

HOURLY_PROFILE = [
    0.40, 0.35, 0.30, 0.28, 0.27, 0.32,
    0.48, 0.65, 0.80, 0.85, 0.88, 0.86,
    0.82, 0.84, 0.87, 0.90, 0.92, 0.95,
    1.00, 0.98, 0.94, 0.88, 0.72, 0.55,
]


def generate_meter_data(n_meters: int = 50, n_days: int = 90, seed: int = 42) -> pd.DataFrame:
    np.random.seed(seed)
    records = []

    end_dt   = datetime.now().replace(second=0, microsecond=0)
    end_dt  -= timedelta(minutes=end_dt.minute % 15)
    start_dt = end_dt - timedelta(days=n_days)
    timestamps = pd.date_range(start=start_dt, end=end_dt, freq="15min")

    meter_zones = {f"MTR-{str(i).zfill(4)}": ZONES[i % len(ZONES)] for i in range(n_meters)}
    theft_meters = set(list(meter_zones.keys())[:max(1, int(n_meters * 0.08))])
    theft_start_day = n_days // 3

    for meter_id, zone in meter_zones.items():
        base_kw  = ZONE_BASE_LOAD[zone] + np.random.uniform(-1.5, 1.5)
        is_theft = meter_id in theft_meters

        for ts in timestamps:
            day_offset   = (ts - start_dt).days
            date_str     = ts.strftime("%Y-%m-%d")
            hour         = ts.hour
            hp           = HOURLY_PROFILE[hour]
            holiday_mult = KA_HOLIDAYS.get(date_str, 1.0)
            weekend_mult = 0.88 if ts.weekday() >= 5 else 1.0
            noise        = np.random.normal(1.0, 0.06)
            consumption  = base_kw * hp * holiday_mult * weekend_mult * noise * 0.25

            if is_theft and day_offset >= theft_start_day:
                consumption *= np.random.uniform(0.12, 0.22)

            records.append({
                "timestamp":         ts,
                "meter_id":          meter_id,
                "zone":              zone,
                "consumption_kwh":   round(max(0.0, consumption), 4),
                "hour":              hour,
                "minute":            ts.minute,
                "day_of_week":       ts.weekday(),
                "month":             ts.month,
                "is_weekend":        int(ts.weekday() >= 5),
                "is_theft_injected": int(is_theft and day_offset >= theft_start_day),
            })

    df = pd.DataFrame(records)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df.sort_values(["meter_id", "timestamp"], inplace=True)
    df.reset_index(drop=True, inplace=True)
    return df


def get_zone_summary(df: pd.DataFrame) -> pd.DataFrame:
    latest_ts = df["timestamp"].max()
    recent    = df[df["timestamp"] >= latest_ts - timedelta(hours=1)]
    summary   = recent.groupby("zone").agg(
        total_kwh   = ("consumption_kwh", "sum"),
        meter_count = ("meter_id",        "nunique"),
        avg_kwh     = ("consumption_kwh", "mean"),
    ).reset_index()
    return summary