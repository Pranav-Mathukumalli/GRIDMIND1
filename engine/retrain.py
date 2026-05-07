"""
GridMind — Auto-Retraining Engine
Reads feedback_log.csv, retrains IsolationForest + XGBoost.
Schedule: every Sunday night via cron.
Manual: python engine/retrain.py --force
"""
import os, sys, pickle, logging
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
import numpy as np

from engine.data_generator import generate_meter_data
from engine.theft_detector import TheftDetector
from engine.forecaster     import DemandForecaster

BASE_DIR   = os.path.join(os.path.dirname(__file__), "..")
DATA_DIR   = os.path.join(BASE_DIR, "data")
MODELS_DIR = os.path.join(BASE_DIR, "models")
LOG_FILE   = os.path.join(DATA_DIR,  "retrain.log")

os.makedirs(DATA_DIR,   exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [Retrain] %(message)s",
    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler(sys.stdout)]
)
log = logging.getLogger(__name__)


def load_feedback() -> pd.DataFrame:
    path = os.path.join(DATA_DIR, "feedback_log.csv")
    if not os.path.exists(path):
        log.warning("No feedback log found.")
        return pd.DataFrame(columns=["meter_id", "action", "timestamp"])
    df = pd.read_csv(path)
    confirmed = len(df[df["action"] == "CONFIRMED"]) if "action" in df.columns else 0
    fa        = len(df[df["action"] == "FALSE_ALARM"]) if "action" in df.columns else 0
    log.info(f"Feedback: {len(df)} records — {confirmed} confirmed, {fa} false alarms")
    return df


def retrain_theft_detector(df_meters, feedback):
    log.info("Retraining TheftDetector...")
    total   = df_meters["meter_id"].nunique()
    conf_n  = len(feedback[feedback["action"] == "CONFIRMED"]) if "action" in feedback.columns else 0
    contamination = min(0.20, max(0.04, conf_n / total)) if conf_n > 0 else 0.08
    log.info(f"Contamination: {contamination:.3f}")
    detector = TheftDetector(contamination=contamination)
    detector.train(df_meters)
    path = os.path.join(MODELS_DIR, "theft_detector.pkl")
    with open(path, "wb") as f:
        pickle.dump(detector, f)
    log.info(f"Saved → {path}")
    return detector


def retrain_forecaster(df_meters):
    log.info("Retraining DemandForecaster...")
    forecaster = DemandForecaster()
    forecaster.train(df_meters)
    path = os.path.join(MODELS_DIR, "forecaster.pkl")
    with open(path, "wb") as f:
        pickle.dump(forecaster, f)
    log.info(f"Saved → {path}")
    return forecaster


def save_summary(feedback, n_alerts):
    conf_n = len(feedback[feedback["action"] == "CONFIRMED"]) if "action" in feedback.columns else 0
    fa_n   = len(feedback[feedback["action"] == "FALSE_ALARM"]) if "action" in feedback.columns else 0
    record = {
        "timestamp":              datetime.now().isoformat(),
        "feedback_records":       len(feedback),
        "confirmed_cases":        conf_n,
        "false_alarms":           fa_n,
        "new_alerts_post_retrain":n_alerts,
        "status":                 "SUCCESS",
    }
    path = os.path.join(DATA_DIR, "retrain_history.csv")
    df   = pd.DataFrame([record])
    df.to_csv(path, mode="a", header=not os.path.exists(path), index=False)
    log.info(f"Summary saved → {path}")
    return record


def run_retraining(force: bool = False) -> dict:
    log.info("=" * 50)
    log.info("  GridMind Auto-Retraining Pipeline")
    log.info(f"  {datetime.now().strftime('%d %B %Y, %H:%M IST')}")
    log.info("=" * 50)

    feedback = load_feedback()
    if len(feedback) == 0 and not force:
        log.info("No feedback available. Use --force to override.")
        return {"status": "skipped", "reason": "insufficient_feedback"}

    log.info("Generating meter data...")
    df_meters  = generate_meter_data(n_meters=50, n_days=90)
    detector   = retrain_theft_detector(df_meters, feedback)
    forecaster = retrain_forecaster(df_meters)

    new_alerts = detector.detect(df_meters)
    log.info(f"Post-retrain alerts: {len(new_alerts)} "
             f"({sum(1 for a in new_alerts if a['severity']=='HIGH')} HIGH)")

    summary = save_summary(feedback, len(new_alerts))
    log.info("Retraining complete ✓")
    return summary


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--force", action="store_true")
    args = p.parse_args()
    print(run_retraining(force=args.force))