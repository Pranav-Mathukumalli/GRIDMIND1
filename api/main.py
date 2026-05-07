"""
GridMind FastAPI Backend
Run: uvicorn api.main:app --reload --port 8000
Docs: http://localhost:8000/docs
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
import pandas as pd
from datetime import datetime

from engine.data_generator import generate_meter_data, get_zone_summary
from engine.forecaster     import DemandForecaster
from engine.theft_detector import TheftDetector
from engine.translator     import build_sms_alert
from alerts.morning_report import generate_morning_report

app = FastAPI(
    title="GridMind API",
    description="BESCOM Smart Meter Intelligence REST API — Team Vision Elite",
    version="1.0.0"
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

security    = HTTPBearer(auto_error=False)
VALID_TOKENS = {"engineer-token-bescom", "admin-token-bescom", "demo-token"}

# ── Startup ───────────────────────────────────────────────────────────────────
print("[GridMind] Generating meter data...")
_df = generate_meter_data(n_meters=50, n_days=90)
print("[GridMind] Training forecaster...")
_forecaster = DemandForecaster(); _forecaster.train(_df)
print("[GridMind] Training theft detector...")
_detector   = TheftDetector();   _detector.train(_df)
print("[GridMind] API Ready ✓")

def verify_token(creds: HTTPAuthorizationCredentials = Depends(security)):
    if creds and creds.credentials in VALID_TOKENS:
        return creds.credentials
    return "demo"

# ── Pydantic Models ───────────────────────────────────────────────────────────
class FeedbackPayload(BaseModel):
    meter_id:     str
    action:       str
    inspector_id: Optional[str] = None
    notes:        Optional[str] = None

class MessagePayload(BaseModel):
    to:          str
    lang:        str            = "en"
    meter_id:    Optional[str]  = None
    zone:        Optional[str]  = None
    risk_lakh:   Optional[float]= 1.5
    custom_text: Optional[str]  = None

# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {"service": "GridMind API", "version": "1.0.0",
            "status": "online", "team": "Vision Elite",
            "timestamp": datetime.now().isoformat()}

@app.get("/health")
def health():
    return {"status": "healthy", "meters_loaded": int(_df["meter_id"].nunique())}

@app.get("/api/v1/zones/summary")
def zone_summary(token: str = Depends(verify_token)):
    summary = get_zone_summary(_df)
    zones_meta = {
        "Koramangala":    {"load_pct": 92, "status": "CRITICAL"},
        "BTM Layout":     {"load_pct": 88, "status": "HIGH"},
        "Electronic City":{"load_pct": 79, "status": "AMBER"},
        "Indiranagar":    {"load_pct": 74, "status": "AMBER"},
        "Jayanagar":      {"load_pct": 71, "status": "AMBER"},
        "Whitefield":     {"load_pct": 58, "status": "NORMAL"},
        "Malleswaram":    {"load_pct": 52, "status": "NORMAL"},
        "Yelahanka":      {"load_pct": 48, "status": "NORMAL"},
        "Hebbal":         {"load_pct": 43, "status": "NORMAL"},
    }
    result = summary.to_dict(orient="records")
    for r in result:
        r.update(zones_meta.get(r["zone"], {}))
    return {"zones": result, "timestamp": datetime.now().isoformat()}

@app.get("/api/v1/forecast/24h")
def forecast_24h(token: str = Depends(verify_token)):
    fdf = _forecaster.predict_next_24h(_df)
    return {
        "forecast":    fdf.to_dict(orient="records"),
        "peak_hour":   int(fdf.loc[fdf["predicted_mw"].idxmax(), "hour"]),
        "peak_mw":     float(fdf["predicted_mw"].max()),
        "generated_at":datetime.now().isoformat(),
    }

@app.get("/api/v1/theft/alerts")
def get_theft_alerts(severity: Optional[str] = None, token: str = Depends(verify_token)):
    alerts = _detector.detect(_df)
    if severity:
        alerts = [a for a in alerts if a["severity"] == severity.upper()]
    return {
        "alerts":        alerts,
        "total":         len(alerts),
        "high_priority": sum(1 for a in alerts if a["severity"] == "HIGH"),
        "timestamp":     datetime.now().isoformat(),
    }

@app.post("/api/v1/theft/feedback")
def submit_feedback(payload: FeedbackPayload, token: str = Depends(verify_token)):
    log_path = os.path.join(os.path.dirname(__file__), "..", "data", "feedback_log.csv")
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    record = {
        "meter_id":    payload.meter_id,
        "action":      payload.action,
        "inspector_id":payload.inspector_id or "unknown",
        "notes":       payload.notes or "",
        "timestamp":   datetime.now().isoformat(),
    }
    pd.DataFrame([record]).to_csv(log_path, mode="a",
        header=not os.path.exists(log_path), index=False)
    return {"status": "logged", "message": f"Feedback for {payload.meter_id} logged.", "record": record}

@app.get("/api/v1/transformers/health")
def transformer_health(token: str = Depends(verify_token)):
    txs = [
        {"id":"TX-01","zone":"Koramangala",    "load_pct":94,"status":"CRITICAL","action":"Immediate maintenance"},
        {"id":"TX-02","zone":"BTM Layout",      "load_pct":76,"status":"WARNING", "action":"Monitor closely"},
        {"id":"TX-03","zone":"Indiranagar",     "load_pct":68,"status":"MODERATE","action":"Regular monitoring"},
        {"id":"TX-04","zone":"Whitefield",      "load_pct":52,"status":"HEALTHY", "action":"None"},
        {"id":"TX-05","zone":"Hebbal",          "load_pct":41,"status":"HEALTHY", "action":"None"},
        {"id":"TX-06","zone":"Electronic City", "load_pct":79,"status":"WARNING", "action":"Evening watch"},
    ]
    return {"transformers": txs, "timestamp": datetime.now().isoformat()}

@app.post("/api/v1/messages/send")
def send_message(payload: MessagePayload, token: str = Depends(verify_token)):
    msg = (build_sms_alert(payload.meter_id, payload.zone, payload.risk_lakh or 1.5, payload.lang)
           if payload.meter_id and payload.zone else payload.custom_text or "No content.")
    log_path = os.path.join(os.path.dirname(__file__), "..", "data", "messages_log.csv")
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    pd.DataFrame([{"to":payload.to,"lang":payload.lang,"msg":msg,
                   "timestamp":datetime.now().isoformat()}]
    ).to_csv(log_path, mode="a", header=not os.path.exists(log_path), index=False)
    return {"status": "sent", "preview": msg[:120], "logged_at": datetime.now().isoformat()}

@app.get("/api/v1/roi/summary")
def roi_summary(token: str = Depends(verify_token)):
    log_path = os.path.join(os.path.dirname(__file__), "..", "data", "feedback_log.csv")
    confirmed = 0
    if os.path.exists(log_path):
        df_log    = pd.read_csv(log_path)
        confirmed = len(df_log[df_log["action"] == "CONFIRMED"]) if "action" in df_log.columns else 0
    total = 18.4 + confirmed * 1.53
    return {
        "alerts_raised":         12 + confirmed,
        "confirmed_cases":       12 + confirmed,
        "revenue_recovered_lakh":round(total, 2),
        "revenue_at_risk_lakh":  8.2,
        "avg_per_case_lakh":     1.53,
        "annual_projection_crore":round(total * 12 / 100, 2),
        "timestamp":             datetime.now().isoformat(),
    }

@app.get("/api/v1/report/generate")
def api_report(token: str = Depends(verify_token)):
    try:
        path = generate_morning_report()
        return {"status": "generated", "path": path, "timestamp": datetime.now().isoformat()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)