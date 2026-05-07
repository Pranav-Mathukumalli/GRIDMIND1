import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys, os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from engine.data_generator import generate_meter_data
from engine.forecaster     import DemandForecaster
from engine.theft_detector import TheftDetector
from engine.translator     import build_sms_alert
from alerts.morning_report import generate_morning_report

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="GridMind — BESCOM Smart Intelligence",
    page_icon="⚡", layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&display=swap');
html,body,[class*="css"]{font-family:'Space Grotesk',sans-serif!important;scroll-behavior:smooth;}
body{background:radial-gradient(circle at 20% 10%, rgba(14,165,233,0.22), transparent 16%),
      radial-gradient(circle at 85% 12%, rgba(168,85,247,0.18), transparent 14%),
      radial-gradient(circle at 18% 92%, rgba(16,185,129,0.14), transparent 14%),
      linear-gradient(180deg,#020617 0%,#040d20 42%,#0d1731 100%);
      min-height:100vh;}
body::before{content:'';position:fixed;inset:0;
      background:repeating-linear-gradient(135deg,rgba(255,255,255,0.04),rgba(255,255,255,0.04) 1px,transparent 1px,transparent 24px);
      pointer-events:none;opacity:0.28;z-index:0;}
.main{background:transparent;position:relative;z-index:1;}
div[data-testid="stSidebar"]{background:linear-gradient(180deg,#070b18,#0f172a 90%);border-right:1px solid rgba(148,163,184,0.08);}
.stButton>button{border-radius:14px;font-weight:700;transition:transform .18s ease,box-shadow .18s ease,background .18s ease;}
.stButton>button:hover{transform:translateY(-1px);box-shadow:0 18px 35px rgba(56,189,248,0.18);}
.css-1aumxhk{color:#e2e8f0;}
.stRadio>div label{font-weight:700;}
div.stSelectbox>div>div>div>div{background:#07111f!important;border-radius:14px;}
div[data-testid="stSidebar"] h2, div[data-testid="stSidebar"] h1{color:#f8fafc!important;}
.stMarkdown>p{color:#cbd5e1;}
.stDataFrame table{border-radius:16px;overflow:hidden;}
.metric-card{background:linear-gradient(135deg,rgba(14,165,233,0.12),rgba(124,58,237,0.12));border:1px solid rgba(148,163,184,0.18);border-radius:18px;padding:18px;box-shadow:0 16px 50px rgba(15,23,42,0.28);}
.metric-card h3{margin:0;color:#fff;font-size:1.05rem;letter-spacing:0.4px;}
.metric-card p{margin:8px 0 0;color:#cbd5e1;font-size:0.95rem;}
.gm-ai-float{position:fixed;bottom:26px;right:26px;z-index:9999;max-width:340px;width:100%;}
.gm-ai-card{background:rgba(8,13,26,0.94);backdrop-filter:blur(24px);border:1px solid rgba(56,189,248,0.18);
             border-radius:24px;padding:20px 20px 16px;box-shadow:0 26px 95px rgba(14,165,233,0.18);}
.gm-ai-card h4{margin:0 0 10px;font-family:'JetBrains Mono',monospace;font-size:1.05rem;color:#e0f2fe;}
.gm-ai-card h5{margin:0;color:#7dd3fc;font-size:0.9rem;letter-spacing:0.8px;}
.gm-ai-card p{margin:10px 0 0;color:#cbd5e1;font-size:0.95rem;line-height:1.5;}
.gm-ai-card button{width:100%;border:none;background:linear-gradient(135deg,#0ea5e9,#7c3aed);color:#fff;padding:13px 16px;
                         border-radius:16px;font-weight:700;cursor:pointer;}
.gm-ai-card button:hover{background:linear-gradient(135deg,#38bdf8,#a855f7);}
.gm-glow{animation:glow 3.2s ease-in-out infinite;}
@keyframes glow{0%,100%{box-shadow:0 0 20px rgba(14,165,233,0.22);}50%{box-shadow:0 0 34px rgba(124,58,237,0.20);}}
.hero-panel{background:linear-gradient(135deg,rgba(14,165,233,0.12),rgba(124,58,237,0.12));border:1px solid rgba(148,163,184,0.18);border-radius:24px;padding:24px;margin-bottom:20px;box-shadow:0 18px 45px rgba(0,0,0,0.16);}
.hero-panel h2{margin:0;font-size:1.45rem;color:#fff;letter-spacing:0.3px;}
.hero-panel p{margin:10px 0 0;color:#cbd5e1;font-size:0.98rem;line-height:1.6;}
.page-tag{display:inline-flex;align-items:center;gap:8px;padding:6px 12px;border-radius:999px;background:rgba(14,165,233,0.12);color:#7dd3fc;font-size:0.82rem;margin-bottom:14px;}
.stMetric{border-radius:18px;padding:16px;background:rgba(15,23,42,0.9);box-shadow:0 18px 45px rgba(0,0,0,0.16);}
.bubble-panel{background:rgba(15,23,42,0.9);border-radius:18px;padding:18px;border:1px solid rgba(94,234,212,0.1);}
.bubble-panel h4{margin:0 0 12px;color:#e0f2fe;}
.bubble-panel p{margin:0;color:#cbd5e1;line-height:1.7;}
.gm-fab{position:fixed;bottom:24px;right:24px;z-index:9998;max-width:320px;width:100%;}
.gm-fab .gm-ai-card{padding:18px;}
.gm-fab .gm-ai-card h4{font-size:1.05rem;}
.gm-fab .gm-ai-card p{font-size:0.92rem;}
.gm-fab-circle{position:fixed;bottom:28px;right:28px;z-index:9999;width:88px;height:88px;border-radius:50%;display:flex;align-items:center;justify-content:center;}
.gm-fab-button{width:100%;height:100%;display:flex;align-items:center;justify-content:center;position:relative;text-decoration:none;}
.gm-fab-icon{width:100%;height:100%;display:flex;align-items:center;justify-content:center;border-radius:50%;border:2px solid rgba(14,165,233,0.35);background:radial-gradient(circle at top left, rgba(56,189,248,0.25), rgba(124,58,237,0.22));box-shadow:0 0 28px rgba(14,165,233,0.2),0 0 42px rgba(124,58,237,0.18);color:#f8fafc;font-size:32px;font-weight:800;transition:transform .2s ease,box-shadow .2s ease;}
.gm-fab-button:hover .gm-fab-icon{transform:scale(1.08);box-shadow:0 0 36px rgba(14,165,233,0.35),0 0 52px rgba(124,58,237,0.28);}
.gm-fab-label{position:absolute;bottom:-32px;left:50%;transform:translateX(-50%);font-size:0.78rem;color:#e2e8f0;background:rgba(15,23,42,0.92);padding:6px 12px;border-radius:999px;border:1px solid rgba(255,255,255,0.08);backdrop-filter:blur(10px);white-space:nowrap;}
@keyframes neonPulse{0%,100%{transform:scale(1);opacity:0.6;}50%{transform:scale(1.16);opacity:0.28;}}
.chart-annotation{font-size:12px;color:#94a3b8;}
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
for k,v in {"role_choice":None,"lang":None,"logged_in":False,
            "user_role":None,"username":"", "page":"📊 Dashboard",
            "sidebar_page":"📊 Dashboard",
            "confirmed_alerts":[],"false_alarms":[],"chat_history":None,
            "assistant_requested":False}.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 — OCCUPATION SELECTION
# ─────────────────────────────────────────────────────────────────────────────
if st.session_state.role_choice is None:
    st.markdown("""
    <div style="text-align:center;padding:70px 20px 20px">
      <div style="font-size:3.5rem;font-weight:800;
           background:linear-gradient(135deg,#7c3aed,#22d3ee);
           -webkit-background-clip:text;-webkit-text-fill-color:transparent;
           letter-spacing:-2px;">⚡ GridMind</div>
      <div style="color:#cbd5e1;font-size:1rem;margin:10px 0 30px">
        Select your profile to continue
      </div>
    </div>
    """, unsafe_allow_html=True)
    r1, r2, r3 = st.columns(3)
    assert st.session_state.role_choice is None
    with r1:
        if st.button("👩‍💼 Admin", use_container_width=True, key="role_admin"):
            st.session_state.role_choice = "Admin"; st.rerun()
    with r2:
        if st.button("🛠️ Engineer", use_container_width=True, key="role_engineer"):
            st.session_state.role_choice = "Engineer"; st.rerun()
    with r3:
        if st.button("🧑‍🏭 Supervisor", use_container_width=True, key="role_supervisor"):
            st.session_state.role_choice = "Supervisor"; st.rerun()
    st.markdown("""
      <div style='text-align:center;color:#94a3b8;margin-top:20px'>
        Each role has a separate employee ID and password for secure access.
      </div>
    """, unsafe_allow_html=True)
    st.stop()

# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 — LANGUAGE SPLASH SCREEN
# ─────────────────────────────────────────────────────────────────────────────
if st.session_state.lang is None:
    selected_role = st.session_state.role_choice
    st.markdown(f"""
    <div style="text-align:center;padding:70px 20px 20px">
      <div style="font-size:3.2rem;font-weight:800;
           background:linear-gradient(135deg,#00d4ff,#a855f7);
           -webkit-background-clip:text;-webkit-text-fill-color:transparent;
           letter-spacing:-1px;">{selected_role} · Select Language</div>
      <div style="color:#cbd5e1;font-size:1rem;margin:10px 0 30px">
        Choose your preferred language for the dashboard.
      </div>
    </div>
    """, unsafe_allow_html=True)
    _, c1, c2, c3, _ = st.columns([1,2,2,2,1])
    with c1:
        if st.button("🇬🇧  English",  use_container_width=True):
            st.session_state.lang = "English"; st.rerun()
    with c2:
        if st.button("🇮🇳  ಕನ್ನಡ",   use_container_width=True):
            st.session_state.lang = "ಕನ್ನಡ";  st.rerun()
    with c3:
        if st.button("🇮🇳  हिंदी",   use_container_width=True):
            st.session_state.lang = "हिंदी";  st.rerun()
    st.stop()

lang = st.session_state.lang

# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — LOGIN (Admin / Engineer / Supervisor)
# ─────────────────────────────────────────────────────────────────────────────
USERS = {
    "admin001":    {"password":"bescom2026","role":"Admin",      "display":"Sai Pranav"},
    "eng001":      {"password":"bescom2026",  "role":"Engineer",   "display":"Kumar"},
    "sup001":      {"password":"bescom2026",   "role":"Supervisor", "display":"Priya"},
}
ROLE_LABELS = {
    "English": {"prompt":"Employee ID","pass":"Password","btn":"Login","invalid":"Invalid ID or password","hint":"Try admin001 / eng001 / sup001"},
    "ಕನ್ನಡ":   {"prompt":"ಕರ್ಮಚಾರಿ ಐಡಿ","pass":"ಪಾಸ್‌ವರ್ಡ್","btn":"ಲಾಗಿನ್","invalid":"ತಪ್ಪಾದ ಐಡಿ ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್","hint":"ಪ್ರಯತ್ನಿಸಿ admin001 / eng001 / sup001"},
    "हिंदी":   {"prompt":"कर्मचारी आईडी","pass":"पासवर्ड","btn":"लॉगिन","invalid":"अमान्य आईडी या पासवर्ड","hint":"प्रयास करें admin001 / eng001 / sup001"},
}

if not st.session_state.logged_in:
    labels = ROLE_LABELS[lang]
    st.markdown(f"""
    <div style="text-align:center;padding:40px 0 20px">
      <span style="font-size:2.4rem;font-weight:800;
        background:linear-gradient(135deg,#00d4ff,#7c3aed);
        -webkit-background-clip:text;-webkit-text-fill-color:transparent;">⚡ GridMind</span>
      <div style="color:#cbd5e1;font-size:1rem;margin-top:10px">
        {st.session_state.role_choice} Login
      </div>
      <div style="color:#94a3b8;font-size:0.9rem;margin-top:6px">
        Enter employee credentials to continue.
      </div>
    </div>""", unsafe_allow_html=True)
    _, mc, _ = st.columns([1.4,1,1.4])
    with mc:
        emp_id = st.text_input(labels["prompt"], placeholder="admin001 / eng001 / sup001")
        pwd    = st.text_input(labels["pass"], type="password")
        if st.button(labels["btn"], use_container_width=True):
            u = USERS.get(emp_id.lower())
            if u and u["password"] == pwd and u["role"] == st.session_state.role_choice:
                st.session_state.logged_in  = True
                st.session_state.user_role  = u["role"]
                st.session_state.username   = u["display"]
                if st.session_state.assistant_requested:
                    open_grid_assistant()
                st.rerun()
            else:
                st.error(labels["invalid"])
        st.caption(labels["hint"])
    st.stop()

# ─────────────────────────────────────────────────────────────────────────────
# DATA LOAD
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_data():
    df = generate_meter_data(n_meters=50, n_days=90)
    f  = DemandForecaster(); f.train(df)
    d  = TheftDetector();    d.train(df)
    return df, f.predict_next_24h(df), d.detect(df)

with st.spinner("Loading GridMind..."):
    df, forecast_df, theft_alerts = load_data()

# ─────────────────────────────────────────────────────────────────────────────
# TRANSLATIONS
# ─────────────────────────────────────────────────────────────────────────────
T = {
    "English": dict(
        title="GridMind — BESCOM Smart Meter Intelligence",
        total_meters="Total Meters Online", theft_alerts_lbl="Active Theft Alerts",
        grid_load="Current Grid Load", revenue="Revenue Recovered",
        zone_map="Zone Risk Heatmap", load_24h="24-Hour Load Trend",
        what_if="What-If Load Simulator", roi_label="Revenue recovered this month",
        theft_title="Theft Detection Alerts", forecast_title="24-Hour Demand Forecast",
        assets_title="Asset Health Monitor", msg_title="Field Messaging System",
        ai_title="GRID Assistant", retrain_title="Model Retraining",
        sidebar_report="Generate Morning Report", sidebar_logout="Logout",
        msg_compose="Compose Alert Message", msg_inbox="Inbox",
        msg_sent_log="Sent Messages Log", msg_send="Send Alert",
        retrain_info="Feedback from confirmed/dismissed alerts is logged here. Retraining adjusts model contamination rate based on confirmed case ratio.",
        retrain_force="Force retrain (ignore feedback count)", retrain_manual="Run Retraining Now",
        ai_subtitle="Ask about grid load, theft alerts, transformer health, demand forecasts in English, ಕನ್ನಡ, or हिंदी.",
        ai_prompt="Ask GridMind AI...", ai_quick="Quick commands",
        chat_bottom="chat-bottom",
    ),
    "ಕನ್ನಡ": dict(
        title="GridMind — BESCOM ಸ್ಮಾರ್ಟ್ ಮೀಟರ್ ಬುದ್ಧಿಮತ್ತೆ",
        total_meters="ಒಟ್ಟು ಮೀಟರ್ ಆನ್‌ಲೈನ್", theft_alerts_lbl="ಸಕ್ರಿಯ ಕಳ್ಳತನ ಎಚ್ಚರಿಕೆ",
        grid_load="ಪ್ರಸ್ತುತ ಗ್ರಿಡ್ ಲೋಡ್", revenue="ಮರಳಿ ಪಡೆದ ಆದಾಯ",
        zone_map="ಝೋನ್ ಅಪಾಯ ನಕ್ಷೆ", load_24h="24 ಗಂಟೆ ಲೋಡ್",
        what_if="ಏನಾದರೆ ಸಿಮ್ಯುಲೇಟರ್", roi_label="ಈ ತಿಂಗಳು ಮರಳಿ ಪಡೆದ ಆದಾಯ",
        theft_title="ಕಳ್ಳತನ ಪತ್ತೆ ಎಚ್ಚರಿಕೆ", forecast_title="24-ಗಂಟೆ ಮುನ್ಸೂಚನೆ",
        assets_title="ಆಸ್ತಿ ಆರೋಗ್ಯ ಮಾನಿಟರ್", msg_title="ಸಂದೇಶ ವ್ಯವಸ್ಥೆ",
        ai_title="GRID ಸಹಾಯಕ", retrain_title="ಮಾದರಿ ಮರು-ತರಬೇತಿ",
        sidebar_report="ಮಾರ್ನಿಂಗ್ ವರದಿ ರಚಿಸಿ", sidebar_logout="ಲಾಗ್ ಔಟ್",
        msg_compose="ಎಚ್ಚರಿಕೆ ಸಂದೇಶ ರಚಿಸಿ", msg_inbox="ಇನ್ಬಾಕ್ಸ್",
        msg_sent_log="ಕಳುಹಿಸಿದ ಸಂದೇಶಗಳ ಲಾಗ್", msg_send="ಎಚ್ಚರಿಕೆ ಕಳುಹಿಸಿ",
        retrain_info="ದೃಢೀಕರಿಸಿದ/ಬೇಸ್‌ ಮಾಡಿದ ಎಚ್ಚರಿಕೆಗಳಿಂದ ಫೀಡ್ಬ್ಯಾಕ್ ಲಾಗ್ ಆಗುತ್ತದೆ. ದೃಡೀಕರಣ ಆಧಾರದ ಮೇಲೆಯೇ ಮರು-ತರಬೇತಿ ಅನುಕ್ರಮಿಸುತ್ತದೆ.",
        retrain_force="ಫೋರ್ಸ್ ಮರು-ತರಬೇತಿ (ಫೀಡ್‌ಬ್ಯಾಕ್ ಎಣಿಕೆಯನ್ನು ಬಿಟ್ಟುಹೋಗಿ)", retrain_manual="ಮರು-ತರಬೇತಿ ಈಗ ರನ್ ಮಾಡಿ",
        ai_subtitle="ಲೋಡ್, ಕಳ್ಳತನ, ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಆರೋಗ್ಯ, ಬೇಡಿಕೆ ಮುನ್ಸೂಚನೆಗಳನ್ನು ಕೇಳಿ.",
        ai_prompt="GridMind AI ಯನ್ನು ಕೇಳಿ...", ai_quick="ತ್ವರಿತ ಆಜ್ಞೆಗಳು",
        chat_bottom="chat-bottom",
    ),
    "हिंदी": dict(
        title="GridMind — BESCOM स्मार्ट मीटर इंटेलिजेंस",
        total_meters="कुल मीटर ऑनलाइन", theft_alerts_lbl="सक्रिय चोरी अलर्ट",
        grid_load="वर्तमान ग्रिड लोड", revenue="वसूल राजस्व",
        zone_map="ज़ोन जोखिम मानचित्र", load_24h="24-घंटे लोड",
        what_if="क्या होगा सिमुलेटर", roi_label="इस महीने वसूल राजस्व",
        theft_title="चोरी पहचान अलर्ट", forecast_title="24-घंटे मांग पूर्वानुमान",
        assets_title="संपत्ति स्वास्थ्य मॉनिटर", msg_title="संदेश प्रणाली",
        ai_title="GRID सहायक", retrain_title="मॉडल पुनः प्रशिक्षण",
        sidebar_report="मॉर्निंग रिपोर्ट बनाएं", sidebar_logout="लॉग आउट",
        msg_compose="अलर्ट संदेश बनाएँ", msg_inbox="इनबॉक्स",
        msg_sent_log="भेजे गए संदेश लॉग", msg_send="अलर्ट भेजें",
        retrain_info="पुष्ट/निरस्त अलर्ट से प्रतिक्रिया लॉग की जाती है। पुष्टि आधारित अनुक्रम पर पुन: प्रशिक्षण समायोजित होता है।",
        retrain_force="बल पुन: प्रशिक्षण (प्रतिक्रिया गणना की परवाह न करें)", retrain_manual="अब पुन: प्रशिक्षण चलाएँ",
        ai_subtitle="लोड, चोरी, ट्रांसफार्मर स्वास्थ्य, मांग पूर्वानुमान पूछें।",
        ai_prompt="GridMind AI से पूछें...", ai_quick="त्वरित कमांड",
        chat_bottom="chat-bottom",
    ),
}
t = T[lang]

def open_grid_assistant():
    st.session_state.page = "🤖 GRID Assistant"
    st.session_state.sidebar_page = "🤖 GRID Assistant"
    st.session_state.assistant_requested = False


def render_grid_assistant_fab():
    st.markdown("""
    <style>
      .gm-fab-form{position:fixed;bottom:28px;right:28px;z-index:9999;display:flex;flex-direction:column;align-items:center;gap:10px;}
      .gm-fab-action{all:unset;cursor:pointer;width:94px;height:94px;display:flex;align-items:center;justify-content:center;border-radius:50%;border:2px solid rgba(14,165,233,0.35);background:radial-gradient(circle at top left, rgba(56,189,248,0.28), rgba(124,58,237,0.22));box-shadow:0 0 30px rgba(14,165,233,0.2),0 0 46px rgba(124,58,237,0.18);color:#f8fafc;font-size:36px;font-weight:800;transition:transform .2s ease,box-shadow .2s ease;}
      .gm-fab-action:hover{transform:scale(1.08);box-shadow:0 0 40px rgba(14,165,233,0.35),0 0 58px rgba(124,58,237,0.28);}
      .gm-fab-label{font-size:0.78rem;color:#e2e8f0;background:rgba(15,23,42,0.92);padding:6px 12px;border-radius:999px;border:1px solid rgba(255,255,255,0.08);backdrop-filter:blur(10px);white-space:nowrap;}
    </style>
    <form action="" method="get" class="gm-fab-form">
      <button type="submit" name="assistant" value="1" class="gm-fab-action" title="Open GRID Assistant">🤖</button>
      <div class="gm-fab-label">GRID Assistant</div>
    </form>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚡ GridMind")
    st.markdown(f"**{st.session_state.username}** · `{st.session_state.user_role}`")
    st.markdown('<span style="color:#10b981;font-size:12px;">● Live</span>', unsafe_allow_html=True)
    st.markdown(f"`{datetime.now().strftime('%d %b %Y, %H:%M')}`")
    st.markdown("---")
    new_lang = st.selectbox("🌐 Language", ["English","ಕನ್ನಡ","हिंदी"],
                            index=["English","ಕನ್ನಡ","हिंदी"].index(lang))
    if new_lang != lang:
        st.session_state.lang = new_lang
        st.session_state.chat_history = None
        st.rerun()
    st.markdown("---")
    if "sidebar_page" not in st.session_state:
        st.session_state.sidebar_page = st.session_state.page

    pages = [
        "📊 Dashboard", "🔍 Theft Alerts", "📈 Demand Forecast",
        "🏗️ Asset Health", "💬 Messages", "🤖 GRID Assistant", "🔄 Retrain Models"
    ]
    if "sidebar_page" not in st.session_state:
        st.session_state.sidebar_page = st.session_state.page

    page = st.radio("Navigate", pages,
                    index=pages.index(st.session_state.sidebar_page), key="sidebar_page")
    if page != st.session_state.page:
        st.session_state.page = page
    st.markdown("---")
    if st.button("📄 Generate Morning Report"):
        with st.spinner("Generating PDF..."):
            path = generate_morning_report()
        st.success("Report ready!")
        try:
            with open(path, "rb") as fh:
                st.download_button("⬇ Download PDF", fh, file_name="gridmind_report.pdf")
        except Exception:
            st.info(f"Saved: {path}")
    if st.button("🚪 Logout"):
        for k in ["logged_in","lang","user_role","username","role_choice","chat_history"]:
            st.session_state[k] = False if k=="logged_in" else None if k in ["lang","user_role","role_choice"] else ""
        st.session_state.page = "📊 Dashboard"
        st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
ZONES_META = [
    {"name":"Koramangala",    "load":92,"status":"CRITICAL","lat":12.9352,"lon":77.6245},
    {"name":"BTM Layout",     "load":88,"status":"HIGH",    "lat":12.9165,"lon":77.6101},
    {"name":"Electronic City","load":79,"status":"AMBER",   "lat":12.8456,"lon":77.6603},
    {"name":"Indiranagar",    "load":74,"status":"AMBER",   "lat":12.9784,"lon":77.6408},
    {"name":"Jayanagar",      "load":71,"status":"AMBER",   "lat":12.9250,"lon":77.5938},
    {"name":"Whitefield",     "load":58,"status":"NORMAL",  "lat":12.9698,"lon":77.7499},
    {"name":"Malleswaram",    "load":52,"status":"NORMAL",  "lat":13.0035,"lon":77.5710},
    {"name":"Yelahanka",      "load":48,"status":"NORMAL",  "lat":13.1006,"lon":77.5963},
    {"name":"Hebbal",         "load":43,"status":"NORMAL",  "lat":13.0450,"lon":77.5950},
]
CMAP = {"CRITICAL":"#ef4444","HIGH":"#f97316","AMBER":"#f59e0b","NORMAL":"#10b981"}

TXS = [
    {"id":"TX-01","zone":"Koramangala",    "load":94,"status":"CRITICAL","trend":[72,78,81,85,89,91,94]},
    {"id":"TX-02","zone":"BTM Layout",      "load":76,"status":"WARNING", "trend":[60,62,65,68,70,73,76]},
    {"id":"TX-03","zone":"Indiranagar",     "load":68,"status":"MODERATE","trend":[55,57,60,62,64,66,68]},
    {"id":"TX-04","zone":"Whitefield",      "load":52,"status":"HEALTHY", "trend":[48,49,50,51,52,51,52]},
    {"id":"TX-05","zone":"Hebbal",          "load":41,"status":"HEALTHY", "trend":[38,39,40,40,41,40,41]},
    {"id":"TX-06","zone":"Electronic City", "load":79,"status":"WARNING", "trend":[65,67,70,72,74,77,79]},
]


def speedometer(value: float, title: str) -> go.Figure:
    color = "#ef4444" if value>=85 else "#f59e0b" if value>=70 else "#10b981"
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        delta={"reference":70,"increasing":{"color":"#ef4444"},"decreasing":{"color":"#10b981"}},
        title={"text":title,"font":{"size":12,"color":"#94a3b8","family":"Space Grotesk"}},
        number={"suffix":"%","font":{"size":26,"color":color,"family":"JetBrains Mono"}},
        gauge={
            "axis":{"range":[0,100],"tickwidth":1,"tickcolor":"#1f2d45","tickfont":{"size":9,"color":"#94a3b8"}},
            "bar":{"color":color,"thickness":0.25},
            "bgcolor":"rgba(0,0,0,0)","borderwidth":0,
            "steps":[
                {"range":[0,70],  "color":"rgba(16,185,129,0.12)"},
                {"range":[70,85], "color":"rgba(245,158,11,0.12)"},
                {"range":[85,100],"color":"rgba(239,68,68,0.12)"},
            ],
            "threshold":{"line":{"color":"#ffffff","width":3},"thickness":0.7,"value":value}
        }
    ))
    fig.update_layout(height=190, margin=dict(l=16,r=16,t=40,b=8),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font_color="#e2e8f0")
    return fig


def usage_comparison_chart(zones: list) -> go.Figure:
    labels = [z["zone"] for z in zones]
    values = [z["load"] for z in zones]
    colors = ["#10b981" if v<70 else "#f59e0b" if v<85 else "#ef4444" for v in values]
    fig = go.Figure(go.Bar(
        x=labels, y=values, marker_color=colors,
        text=[f"{v}%" for v in values], textposition="outside", opacity=0.92
    ))
    fig.update_layout(
        height=260, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e2e8f0", size=11), margin=dict(l=10,r=10,t=24,b=20),
        xaxis=dict(tickangle=-15, tickfont=dict(size=11), gridcolor="rgba(255,255,255,0.08)"),
        yaxis=dict(range=[0,110], gridcolor="rgba(255,255,255,0.08)", title="Load %")
    )
    return fig


def shap_chart(shap_values: dict) -> go.Figure:
    labels = [k.replace("_"," ").title() for k in shap_values]
    vals   = list(shap_values.values())
    clrs   = ["#ef4444" if v>0.2 else "#f59e0b" if v>0.1 else "#64748b" for v in vals]
    fig = go.Figure(go.Bar(x=vals, y=labels, orientation="h", marker_color=clrs,
                           text=[f"{v:.3f}" for v in vals], textposition="outside"))
    fig.update_layout(height=190, margin=dict(l=10,r=60,t=8,b=8),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#94a3b8",size=10), xaxis=dict(visible=False),
                      yaxis=dict(gridcolor="rgba(0,0,0,0)"))
    return fig


def peer_chart(peers: list, flagged_id: str) -> go.Figure:
    fig = go.Figure()
    for p in peers:
        if not p.get("daily_kwh"): continue
        col = "#ef4444" if p["is_flagged"] else "rgba(100,116,139,0.4)"
        fig.add_trace(go.Scatter(
            x=p.get("dates", list(range(len(p["daily_kwh"])))),
            y=p["daily_kwh"], mode="lines", name=p["meter_id"],
            line=dict(color=col, width=3 if p["is_flagged"] else 1),
            opacity=1 if p["is_flagged"] else 0.5
        ))
    fig.update_layout(height=210, margin=dict(l=10,r=10,t=8,b=28),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#94a3b8",size=9),
                      legend=dict(font=dict(size=8),bgcolor="rgba(0,0,0,0)"),
                      xaxis=dict(gridcolor="rgba(255,255,255,0.05)",tickfont=dict(size=8)),
                      yaxis=dict(
                          gridcolor="rgba(255,255,255,0.05)",
                          title=dict(
                              text="kWh/day",
                              font=dict(size=9)
                          )
                      ))
    return fig


def log_feedback(meter_id, action, severity, risk, username):
    path = os.path.join(os.path.dirname(__file__),"..","data","feedback_log.csv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pd.DataFrame([{"meter_id":meter_id,"action":action,"severity":severity,
                   "risk_lakh":risk,"inspector":username,
                   "timestamp":datetime.now().isoformat()}]
    ).to_csv(path, mode="a", header=not os.path.exists(path), index=False)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: DASHBOARD
# ─────────────────────────────────────────────────────────────────────────────
if page == "📊 Dashboard":
    st.title(t["title"])
    st.markdown('<div class="page-tag">Live Intelligence · GridMind Pulse · 24/7 BESCOM Insights</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="hero-panel">
      <div style="display:grid;grid-template-columns:1.5fr 0.9fr;gap:18px;align-items:center;">
        <div>
          <h2>One dashboard for energy operations, theft detection, and transformer health.</h2>
          <p>Track live grid stability, recover revenue, and act faster with predictive alerts — powered by a smart AI assistant and real-time analytics.</p>
        </div>
        <div style="display:flex;flex-direction:column;gap:10px;">
          <div style="background:rgba(14,165,233,0.12);border-radius:14px;padding:12px;">
            <strong style="color:#0ea5e9;">Live Grid Score</strong><br><span style="font-size:1.3rem;color:#fff;">82%</span>
          </div>
          <div style="background:rgba(124,58,237,0.12);border-radius:14px;padding:12px;">
            <strong style="color:#c084fc;">AI Confidence</strong><br><span style="font-size:1.3rem;color:#fff;">94%</span>
          </div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    c1,c2,c3,c4 = st.columns(4)
    roi = 18.4 + len(st.session_state.confirmed_alerts)*1.53
    curr_mw = int(df.groupby("timestamp")["consumption_kwh"].sum().iloc[-1]*4)
    c1.metric(t["total_meters"],       "12,847",              "↑ 23 today")
    c2.metric(t["theft_alerts_lbl"],   len(theft_alerts),     f"{sum(1 for a in theft_alerts if a['severity']=='HIGH')} HIGH", delta_color="inverse")
    c3.metric(t["grid_load"],          f"{curr_mw} MW",       "82% capacity")
    c4.metric(t["revenue"],            f"₹{roi:.1f}L",        f"{12+len(st.session_state.confirmed_alerts)} cases")
    st.markdown("---")

    cl, cr = st.columns([1.2, 1])
    with cl:
        st.subheader(t["zone_map"])
        tab_map, tab_grid = st.tabs(["🗺️ Map View", "⬛ Grid View"])
        with tab_map:
            mdf = pd.DataFrame(ZONES_META)
            fig_map = go.Figure(go.Scattermapbox(
                lat=mdf["lat"], lon=mdf["lon"],
                mode="markers+text",
                marker=dict(size=mdf["load"]*0.5, color=[CMAP[s] for s in mdf["status"]], opacity=0.85),
                text=mdf["name"], textposition="top right",
                customdata=mdf[["load","status"]].values,
                hovertemplate="<b>%{text}</b><br>Load: %{customdata[0]}%<br>%{customdata[1]}<extra></extra>"
            ))
            fig_map.update_layout(
                mapbox=dict(style="carto-darkmatter", center=dict(lat=12.97, lon=77.59), zoom=10),
                height=290, margin=dict(l=0,r=0,t=0,b=0)
            )
            st.plotly_chart(fig_map, use_container_width=True)
        with tab_grid:
            gc = st.columns(3)
            for i, z in enumerate(ZONES_META):
                c = CMAP[z["status"]]
                with gc[i%3]:
                    st.markdown(f"""
                    <div style="background:rgba(0,0,0,0.2);border:1px solid {c}44;
                         border-radius:10px;padding:12px;text-align:center;margin-bottom:8px">
                      <div style="font-size:11px;font-weight:600;color:{c}">{z['name']}</div>
                      <div style="font-size:22px;font-weight:700;color:{c};
                           font-family:'JetBrains Mono',monospace">{z['load']}%</div>
                      <div style="font-size:10px;color:#64748b">{z['status']}</div>
                    </div>""", unsafe_allow_html=True)

    with cr:
        st.subheader(t["load_24h"])
        loads = [35,28,22,19,18,21,38,55,72,81,88,85,79,82,87,91,88,82,79,85,94,92,87,80]
        bclrs = ["#ef4444" if v>85 else "#f59e0b" if v>70 else "#10b981" for v in loads]
        fig_b = go.Figure(go.Bar(x=[f"{h:02d}:00" for h in range(24)], y=loads,
                                  marker_color=bclrs,
                                  hovertemplate="%{x}: %{y}%<extra></extra>"))
        fig_b.update_layout(height=185, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                             font=dict(color="#94a3b8",size=8), showlegend=False,
                             margin=dict(l=10,r=10,t=8,b=8),
                             xaxis=dict(tickfont=dict(size=7)),
                             yaxis=dict(gridcolor="rgba(255,255,255,0.05)"))
        st.plotly_chart(fig_b, use_container_width=True)
        roi_v = 18.4 + len(st.session_state.confirmed_alerts)*1.53
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,rgba(0,212,255,0.07),rgba(124,58,237,0.07));
             border:1px solid rgba(0,212,255,0.2);border-radius:12px;
             padding:14px;text-align:center;margin-top:6px">
          <div style="font-size:2.3rem;font-weight:700;color:#00d4ff;
               font-family:'JetBrains Mono',monospace">₹{roi_v:.1f}L</div>
          <div style="color:#64748b;font-size:11px;margin-top:3px">
            {t['roi_label']} · {12+len(st.session_state.confirmed_alerts)} cases
          </div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.subheader(f"⚙️ {t['what_if']}")
    sc1, sc2 = st.columns([2,1])
    with sc1:
        z_pick = st.selectbox("Zone", [z["name"] for z in ZONES_META])
        base   = next(z["load"] for z in ZONES_META if z["name"]==z_pick)
        inc    = st.slider(f"Load increase in {z_pick} (%)", 0, 100, 20)
        new_l  = min(100, base + int(base*inc/100))
    with sc2:
        st.markdown("<br>", unsafe_allow_html=True)
        if   new_l>=100: st.error(f"🚨 {new_l}% — CRITICAL OVERLOAD")
        elif new_l>= 85: st.warning(f"⚠️ {new_l}% — HIGH RISK")
        elif new_l>= 70: st.warning(f"⚠️ {new_l}% — AMBER")
        else:             st.success(f"✅ {new_l}% — NORMAL")
        st.plotly_chart(speedometer(new_l, f"{z_pick} Simulated"), use_container_width=True)

    st.markdown("---")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: THEFT ALERTS
# ─────────────────────────────────────────────────────────────────────────────
elif page == "🔍 Theft Alerts":
    st.title(t["theft_title"])
    active = [a for a in theft_alerts
              if a["meter_id"] not in st.session_state.confirmed_alerts+st.session_state.false_alarms]
    high_n  = sum(1 for a in active if a["severity"]=="HIGH")
    med_n   = sum(1 for a in active if a["severity"]=="MEDIUM")

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("High Priority",   high_n, delta_color="inverse")
    c2.metric("Medium Priority", med_n)
    c3.metric("Confirmed",       len(st.session_state.confirmed_alerts))
    c4.metric("Revenue at Risk", f"₹{sum(a.get('risk_lakh',1.5) for a in active):.1f}L", delta_color="inverse")
    with st.container():
        severity = [high_n, med_n, max(0, len(active) - high_n - med_n)]
        labels = ["High","Medium","Low"]
        colors = ["#ef4444","#f59e0b","#10b981"]
        fig_severity = go.Figure(go.Pie(labels=labels, values=severity, hole=0.65,
                                       marker=dict(colors=colors), textinfo="label+value"))
        fig_severity.update_layout(height=260, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                   font=dict(color="#e2e8f0", size=11), margin=dict(l=10,r=10,t=15,b=10),
                                   legend=dict(orientation="h", y=-0.12))
        st.plotly_chart(fig_severity, use_container_width=True)
    st.markdown("---")

    if not active:
        st.success("✅ All alerts processed!")
    else:
        for alert in active:
            mid   = alert["meter_id"];  sev  = alert["severity"]
            zone  = alert.get("zone",""); drop = alert.get("drop_pct",0)
            conf  = alert.get("shap_confidence",0.8)
            risk  = alert.get("risk_lakh",1.5)
            phase = alert.get("phase_imbalance",0)
            shap_v= alert.get("shap_values",{})
            peers = alert.get("peer_comparison",[])
            col   = "#ef4444" if sev=="HIGH" else "#f59e0b"
            icon  = "⚡" if sev=="HIGH" else "⚠️"

            with st.expander(
                f"{icon} Meter #{mid} — {zone}  |  {sev}  |  ₹{risk:.1f}L at risk",
                expanded=(sev=="HIGH")
            ):
                mc1,mc2,mc3 = st.columns(3)
                mc1.metric("Consumption Drop",  f"{drop:.0f}%",     delta_color="inverse")
                mc2.metric("SHAP Confidence",   f"{conf*100:.0f}%")
                mc3.metric("Phase Imbalance",   f"{phase*100:.0f}%",delta_color="inverse")

                sms_kn = build_sms_alert(mid, zone, risk, "kn").replace("\n"," · ")
                sms_hi = build_sms_alert(mid, zone, risk, "hi").replace("\n"," · ")
                st.markdown(f"""
                <div style="background:#0f1a2e;border-left:3px solid {col};
                     border-radius:8px;padding:10px 14px;margin:8px 0;font-size:12px">
                  <span style="color:#a5d6a7">🇮🇳 ಕನ್ನಡ SMS: </span>
                  <span style="color:#a5d6a7">{sms_kn}</span>
                </div>
                <div style="background:#0f1a2e;border-left:3px solid {col};
                     border-radius:8px;padding:10px 14px;margin:8px 0;font-size:12px">
                  <span style="color:#90caf9">🇮🇳 हिंदी SMS: </span>
                  <span style="color:#90caf9">{sms_hi}</span>
                </div>""", unsafe_allow_html=True)

                tc1, tc2 = st.columns(2)
                with tc1:
                    st.markdown("**SHAP Feature Importance**")
                    if shap_v:
                        st.plotly_chart(shap_chart(shap_v), use_container_width=True)
                with tc2:
                    if peers:
                        st.markdown(f"**Peer Comparison — {zone}** (flagged meter in red)")
                        st.plotly_chart(peer_chart(peers, mid), use_container_width=True)

                bc1, bc2 = st.columns(2)
                with bc1:
                    if st.button("✓ Confirm Theft", key=f"conf_{mid}"):
                        st.session_state.confirmed_alerts.append(mid)
                        log_feedback(mid,"CONFIRMED",sev,risk,st.session_state.username)
                        st.success("Confirmed! Inspector dispatched. Logged for Sunday retraining.")
                        st.rerun()
                with bc2:
                    if st.button("✗ False Alarm", key=f"fa_{mid}"):
                        st.session_state.false_alarms.append(mid)
                        log_feedback(mid,"FALSE_ALARM",sev,risk,st.session_state.username)
                        st.info("Marked false alarm. Feedback logged.")
                        st.rerun()

    st.markdown("---")
    st.subheader("Recovery Statistics")
    rc1,rc2,rc3,rc4 = st.columns(4)
    rc1.metric("Total Alerts", len(theft_alerts))
    rc2.metric("Confirmed",    len(st.session_state.confirmed_alerts))
    rc3.metric("False Alarms", len(st.session_state.false_alarms))
    rc4.metric("Recovered",    f"₹{18.4+len(st.session_state.confirmed_alerts)*1.53:.1f}L")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: DEMAND FORECAST
# ─────────────────────────────────────────────────────────────────────────────
elif page == "📈 Demand Forecast":
    st.title(t["forecast_title"])
    st.markdown('<div class="page-tag">Predictive Demand · Peak risk forecast</div>', unsafe_allow_html=True)
    if forecast_df is not None and not forecast_df.empty:
        peak = int(forecast_df["predicted_mw"].max())
        peak_hr = int(forecast_df.loc[forecast_df["predicted_mw"].idxmax(), "hour"])
        m1, m2, m3 = st.columns(3)
        m1.metric("Peak Demand", f"{peak} MW", f"{peak_hr}:00 hrs")
        m2.metric("High Risk Hours", f"{sum(forecast_df['predicted_mw'] >= 900)}", "Capacity pressure")
        m3.metric("Forecast Range", f"{int(forecast_df['predicted_mw'].min())}–{peak} MW", "24 hours")
    cl, cr = st.columns([1.5, 1])
    with cl:
        st.subheader("24-Hour Forecast — Bangalore Grid")
        if forecast_df is not None and not forecast_df.empty:
            fc_c = ["#ef4444" if v>=1200 else "#f59e0b" if v>=900 else "#10b981"
                    for v in forecast_df["predicted_mw"]]
            fig_fc = go.Figure()
            fig_fc.add_hrect(y0=1200,y1=1600,fillcolor="red",   opacity=0.04,line_width=0)
            fig_fc.add_hrect(y0=900, y1=1200,fillcolor="orange",opacity=0.04,line_width=0)
            fig_fc.add_trace(go.Scatter(
                x=forecast_df["hour"], y=forecast_df["predicted_mw"],
                mode="lines+markers", fill="tozeroy",
                line=dict(color="#00d4ff",width=2),
                fillcolor="rgba(0,212,255,0.06)",
                marker=dict(color=fc_c,size=8),
                hovertemplate="%{x}:00 → %{y:.0f} MW<extra></extra>"
            ))
            fig_fc.update_layout(
                height=340,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#94a3b8"),margin=dict(l=10,r=10,t=10,b=10),
                xaxis=dict(title="Hour",gridcolor="rgba(255,255,255,0.05)",tickmode="linear",dtick=2),
                yaxis=dict(title="MW",  gridcolor="rgba(255,255,255,0.05)")
            )
            st.plotly_chart(fig_fc, use_container_width=True)
        else:
            st.info("Forecast loading...")

    with cr:
        st.subheader("Zone Peak Predictions")
        st.dataframe(pd.DataFrame([
            {"Zone":"Koramangala",    "Peak MW":1420,"Time":"7–8 PM",  "Status":"CRITICAL"},
            {"Zone":"BTM Layout",     "Peak MW":1180,"Time":"8–9 PM",  "Status":"HIGH"},
            {"Zone":"Electronic City","Peak MW":1050,"Time":"9–10 PM", "Status":"AMBER"},
            {"Zone":"Whitefield",     "Peak MW": 890,"Time":"6–7 PM",  "Status":"NORMAL"},
        ]), use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("Karnataka Holiday Calendar")
        st.dataframe(pd.DataFrame([
            {"Event":"Dasara",       "Date":"Oct 2",  "Impact":"+34% load"},
            {"Event":"Rajyotsava",   "Date":"Nov 1",  "Impact":"+18% load"},
            {"Event":"Next Weekend", "Date":"Sat–Sun","Impact":"−12% load"},
        ]), use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: ASSET HEALTH
# ─────────────────────────────────────────────────────────────────────────────
elif page == "🏗️ Asset Health":
    st.title(t["assets_title"])
    st.caption("Digital Twin health indices for BESCOM distribution transformers — real-time speedometers.")

    summary_1 = sum(tx["load"] for tx in TXS)/len(TXS)
    summary_2 = len([tx for tx in TXS if tx["load"] >= 85])
    summary_3 = len([tx for tx in TXS if tx["load"] < 70])
    c1, c2, c3 = st.columns(3)
    c1.markdown(f"""
        <div class='metric-card'>
          <h3>Average Transformer Load</h3>
          <p>{summary_1:.1f}% across active transformers</p>
        </div>
    """, unsafe_allow_html=True)
    c2.markdown(f"""
        <div class='metric-card'>
          <h3>High Risk Units</h3>
          <p>{summary_2} transformer(s) above 85%</p>
        </div>
    """, unsafe_allow_html=True)
    c3.markdown(f"""
        <div class='metric-card'>
          <h3>Healthy Units</h3>
          <p>{summary_3} transformer(s) below 70%</p>
        </div>
    """, unsafe_allow_html=True)

    st.subheader("Digital Twin Speedometers")
    sp_cols = st.columns(3)
    for i, tx in enumerate(TXS):
        with sp_cols[i%3]:
            st.plotly_chart(speedometer(tx["load"], f"{tx['id']} · {tx['zone']}"),
                            use_container_width=True)

    st.plotly_chart(usage_comparison_chart(TXS), use_container_width=True)
    st.markdown("---")
    st.subheader("Transformer Status Table")
    tx_df = pd.DataFrame([{
        "ID":       tx["id"],
        "Zone":     tx["zone"],
        "Load %":   f"{tx['load']}%",
        "Status":   tx["status"],
        "7d Trend": f"↑ {tx['trend'][-1]-tx['trend'][0]}%",
    } for tx in TXS])
    st.dataframe(tx_df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("7-Day Health Timeline")
    sel = st.selectbox("Select Transformer", [f"{tx['id']} — {tx['zone']}" for tx in TXS])
    sd  = next(tx for tx in TXS if tx["id"] in sel)
    days = ["Mon","Tue","Wed","Thu","Fri","Sat","Today"]
    hclr = ["#10b981" if v<70 else "#f59e0b" if v<85 else "#ef4444" for v in sd["trend"]]
    fig_h = go.Figure(go.Bar(x=days, y=sd["trend"], marker_color=hclr,
                              text=[f"{v}%" for v in sd["trend"]], textposition="outside",
                              hovertemplate="%{x}: %{y}%<extra></extra>"))
    fig_h.update_layout(height=240, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                         font=dict(color="#94a3b8"), margin=dict(l=10,r=10,t=30,b=10),
                         yaxis=dict(range=[0,110],gridcolor="rgba(255,255,255,0.05)"))
    st.plotly_chart(fig_h, use_container_width=True)
    delta = sd["trend"][-1] - sd["trend"][0]
    if   delta > 15: st.error(f"⚠️ {sd['id']} load up +{delta}% this week. Schedule maintenance.")
    elif delta >  5: st.warning(f"📈 {sd['id']} rising +{delta}%. Monitor closely.")
    else:             st.success(f"✅ {sd['id']} stable. No action required.")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: MESSAGES
# ─────────────────────────────────────────────────────────────────────────────
elif page == "💬 Messages":
    st.title(t["msg_title"])
    with st.expander("📤 Compose Alert Message", expanded=False):
        mc1, mc2 = st.columns(2)
        with mc1:
            recipient  = st.selectbox("Send To", [
                "Lineman — BTM Zone (Rajesh)",
                "Lineman — Koramangala (Suresh)",
                "Engineer — Control Room (Kumar)",
                "Supervisor — South Division",
                "All Field Staff"
            ])
            msg_lang   = st.selectbox("Language", ["English","ಕನ್ನಡ","हिंदी"])
        with mc2:
            alert_type = st.selectbox("Alert Type", [
                "Theft Alert — Physical Inspection Required",
                "Transformer Overload Warning",
                "Peak Demand Alert","Custom Message"
            ])
            priority   = st.selectbox("Priority", ["HIGH","MEDIUM","LOW"])
        DFLT = {
            "English":"Urgent: Inspect Meter #BTM-1133. Suspected bypass. ₹1.8L at risk. — GridMind",
            "ಕನ್ನಡ": "ತ್ವರಿತ: ಮೀಟರ್ #BTM-1133 ತಪಾಸಣೆ ಮಾಡಿ. ₹1.8 ಲಕ್ಷ ಅಪಾಯ. — GridMind",
            "हिंदी": "अत्यावश्यक: मीटर #BTM-1133 जांचें। ₹1.8L जोखिम। — GridMind"
        }
        msg_body = st.text_area("Message", value=DFLT.get(msg_lang,""))
        if st.button("📤 Send Alert", type="primary"):
            path = os.path.join(os.path.dirname(__file__),"..","data","messages_log.csv")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            pd.DataFrame([{"to":recipient,"lang":msg_lang,"type":alert_type,
                            "priority":priority,"msg":msg_body,
                            "from":st.session_state.username,
                            "timestamp":datetime.now().isoformat()}]
            ).to_csv(path, mode="a", header=not os.path.exists(path), index=False)
            st.success(f"✅ Sent to {recipient} in {msg_lang}")

    st.subheader("📥 Inbox")
    INBOX = [
        {"from":"Lineman Rajesh","time":"2 min ago",  "color":"#ef4444","unread":True,
         "msg":"Meter BTM-1133 confirmed. Bypass wire found behind meter box. Disconnected."},
        {"from":"Engineer Kumar","time":"18 min ago", "color":"#f59e0b","unread":True,
         "msg":"TX-01 Koramangala at 94%. Initiating load shedding protocol Zone 3 per GridMind."},
        {"from":"GridMind AI",   "time":"1 hr ago",   "color":"#00d4ff","unread":False,
         "msg":"Morning Report ready. 3 critical zones, 7 theft alerts. Peak: 1,420 MW at 7–8 PM."},
        {"from":"Supervisor Prakash","time":"3 hr ago","color":"#10b981","unread":False,
         "msg":"ಕೋರಮಂಗಲ ಮೀಟರ್ KRM-2847 ತಪಾಸಣೆ ನಿಗದಿ. ತಂಡ ಮಧ್ಯಾಹ್ನ ಹೋಗಲಿದೆ."},
        {"from":"GridMind AI",   "time":"5 hr ago",   "color":"#7c3aed","unread":False,
         "msg":"आज रात पीक डिमांड 1,420 MW का अनुमान। कोरमंगला में लोड शेडिंग की सिफारिश।"},
    ]
    for m in INBOX:
        dot = "🔵 " if m["unread"] else ""
        st.markdown(f"""
        <div style="background:#111827;border-radius:10px;padding:14px;margin-bottom:8px;
             border:1px solid rgba(255,255,255,0.06);display:flex;gap:12px;align-items:flex-start">
          <div style="width:36px;height:36px;border-radius:50%;background:{m['color']}22;
               color:{m['color']};display:flex;align-items:center;justify-content:center;
               font-weight:700;font-size:14px;flex-shrink:0">{m['from'][0]}</div>
          <div style="flex:1">
            <div style="display:flex;gap:12px;align-items:center;margin-bottom:4px">
              <strong style="font-size:13px">{dot}{m['from']}</strong>
              <span style="font-size:11px;color:#64748b">{m['time']}</span>
            </div>
            <div style="font-size:13px;color:#94a3b8;line-height:1.5">{m['msg']}</div>
          </div>
        </div>""", unsafe_allow_html=True)

    log_p = os.path.join(os.path.dirname(__file__),"..","data","messages_log.csv")
    if os.path.exists(log_p):
        st.markdown("---")
        st.subheader("Sent Messages Log")
        mlog = pd.read_csv(log_p)
        st.dataframe(mlog.tail(20), use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: GRID ASSISTANT
# ─────────────────────────────────────────────────────────────────────────────
elif page == "🤖 GRID Assistant":
    st.title(t["ai_title"])
    st.markdown('<div class="page-tag">Conversational Operations · Multilingual Grid Intelligence</div>', unsafe_allow_html=True)
    st.caption(t["ai_subtitle"])
    st.markdown("""
    <div class="bubble-panel">
      <h4>Ask GRID anything</h4>
      <p>Use quick prompts below or type your own question in English, ಕನ್ನಡ, or हिंदी. GRID will highlight urgent alerts, forecast risk, transformer health, and revenue metrics.</p>
    </div>
    """, unsafe_allow_html=True)

    QUICK = [
        "What is the current grid load?",
        "Show top theft alerts",
        "Which transformers are at risk?",
        "What is tonight's peak demand?",
        "ಇಂದು ಕಳ್ಳತನ ಎಚ್ಚರಿಕೆಗಳು ಯಾವುವು?",
        "आज की चोरी रिपोर्ट दिखाओ",
        "What is this month's ROI?",
        "Explain phase imbalance detection",
    ]
    qc = st.columns(4)
    for i, cmd in enumerate(QUICK):
        if qc[i%4].button(cmd, key=f"qc{i}"):
            st.session_state["_ai_pre"] = cmd

    st.markdown("---")
    welcome_map = {
        "English":"Hello! I'm GridMind AI. Ask me about load status, theft alerts, transformer health, phase imbalance, or demand forecasts.",
        "ಕನ್ನಡ":"ನಮಸ್ಕಾರ! ನಾನು GridMind AI. ಲೋಡ್, ಕಳ್ಳತನ, ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಬಗ್ಗೆ ಕೇಳಿ.",
        "हिंदी":"नमस्ते! मैं GridMind AI। लोड, चोरी, ट्रांसफार्मर के बारे में पूछें।"
    }
    if st.session_state.chat_history is None:
        st.session_state.chat_history = [{"role":"assistant","content":welcome_map[lang]}]

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    prefill = st.session_state.pop("_ai_pre", "")
    user_input = st.chat_input(t["ai_prompt"]) or (prefill or None)

    if user_input:
        st.session_state.chat_history.append({"role":"user","content":user_input})
        with st.chat_message("user"): st.write(user_input)

        low = user_input.lower()
        n   = len(theft_alerts)
        nh  = sum(1 for a in theft_alerts if a["severity"]=="HIGH")
        roi = 18.4 + len(st.session_state.confirmed_alerts)*1.53

        response_map = {
            "load": {
                "English": f"Current grid load is {int(df.groupby('timestamp')['consumption_kwh'].sum().iloc[-1]*4)} MW — 82% of capacity. Koramangala CRITICAL at 92%. BTM Layout at 88%. Load shedding recommended for 2 zones tonight.",
                "ಕನ್ನಡ": f"ಪ್ರಸ್ತುತ ಗ್ರಿಡ್ ಲೋಡ್ {int(df.groupby('timestamp')['consumption_kwh'].sum().iloc[-1]*4)} MW — 82% ಸಾಮರ್ಥ್ಯದ. ಕೋರಮಂಗಲ 92% ಗಂಭೀರ. BTM ಲೇಔಟ್ 88%. ಎರಡು ವಲಯಗಳಿಗೆ ಶೆಡ್ಡಿಂಗ್ ಶಿಫಾರಸು.",
                "हिंदी": f"वर्तमान ग्रिड लोड {int(df.groupby('timestamp')['consumption_kwh'].sum().iloc[-1]*4)} MW — 82% क्षमता। कोरमंगला 92% पर CRITICAL है। BTM लेआउट 88% पर है। दो क्षेत्रों के लिए लोड शेडिंग सिफ़ारिश।",
            },
            "theft": {
                "English": f"{n} active theft alerts ({nh} HIGH). Meter KRM-2847 highest — 82% consumption drop, SHAP confidence 94%, phase imbalance 78%. ₹2.3L monthly risk. Inspector dispatched.",
                "ಕನ್ನಡ": f"{n} ಸಕ್ರಿಯ ಕಳ್ಳತನ ಎಚ್ಚರಿಕೆಗಳು ({nh} HIGH). ಮೀಟರ್ KRM-2847 ಅತ್ಯಂತ ಅಪಾಯದಲ್ಲಿದೆ — 82% ಇಳಿವು, SHAP ವಿಶ್ವಾಸ 94%, ಫೇಸ್ ಅಸಮತೋಲನ 78%. ₹2.3 ಲಕ್ಷ ಅಪಾಯ. ತಪಾಸಕನ್ನು ಕಳುಹಿಸಲಾಗಿದೆ.",
                "हिंदी": f"{n} सक्रिय चोरी अलर्ट ({nh} HIGH). मीटर KRM-2847 सबसे ज्यादा जोखिम पर — 82% गिरावट, SHAP विश्वसनीयता 94%, चरण असंतुलन 78%. ₹2.3L जोखिम में। निरीक्षक भेजा गया।",
            },
            "transformer": {
                "English": "TX-01 Koramangala 94% — CRITICAL. TX-02 BTM Layout 76% — WARNING. TX-04 Whitefield and TX-05 Hebbal healthy under 55%. Preventive maintenance recommended.",
                "ಕನ್ನಡ": "TX-01 ಕೋರಮಂಗಲ 94% — ಗಂಭೀರ. TX-02 BTM 76% — ಎಚ್ಚರಿಕೆ. TX-04 ವೈಟ್‌ಫೀಲ್ಡ್ ಮತ್ತು TX-05 ಹೆಬ್ಬಾಳ್ 55% ಕೆಳಗೆ ಆರೋಗ್ಯಕರ. ತಡೆಗಟ್ಟು ನಿರ್ವಹಣೆ ಶಿಫಾರಸು.",
                "हिंदी": "TX-01 कोरमंगला 94% — CRITICAL। TX-02 BTM 76% — WARNING। TX-04 व्हाइटफील्ड और TX-05 हेब्बल 55% से नीचे स्वस्थ हैं। रोकथामात्मक रखरखाव की सिफ़ारिश।",
            },
            "forecast": {
                "English": "Tonight's peak forecast: 1,420 MW at 7–8 PM. Koramangala, BTM, Electronic City highest risk. Load shedding plan recommended from 6 PM.",
                "ಕನ್ನಡ": "ಇಂದು ರಾತ್ರಿಯ ಗರಿಷ್ಠ ಮುನ್ಸೂಚನೆ: 1,420 MW 7–8 PM. ಕೋರಮಂಗಲ, BTM, ಎಲೆಕ್ಟ್ರಾನಿಕ್ ಸಿಟಿ ಉಚ್ಚ ಅಪಾಯ. 6 PM ರಿಂದ ಶೆಡ್ಡಿಂಗ್ ಯೋಜನೆ ಶಿಫಾರಸು.",
                "हिंदी": "आज रात चरम अनुमान: 1,420 MW 7–8 PM पर। कोरमंगला, BTM, इलेक्ट्रॉनिक सिटी उच्चतम जोखिम पर। शाम 6 बजे से लोड शेडिंग योजना सुझाई जाती है।",
            },
            "roi": {
                "English": f"This month: {12+len(st.session_state.confirmed_alerts)} confirmed cases. ₹{roi:.1f}L recovered. Annual projection: ₹{roi*12/100:.1f} Crore.",
                "ಕನ್ನಡ": f"ಈ ತಿಂಗಳು: {12+len(st.session_state.confirmed_alerts)} ದೃಢೀಕರಿಸಿದ ಪ್ರಕರಣಗಳು. ₹{roi:.1f} ಲಕ್ಷ ಮರಳಿ ಪಡೆದಿದೆ. ವಾರ್ಷಿಕ ಪ್ರೊಜೆಕ್ಷನ್: ₹{roi*12/100:.1f} ಕೋಟಿ.",
                "हिंदी": f"इस महीने: {12+len(st.session_state.confirmed_alerts)} पुष्टि किए गए मामले। ₹{roi:.1f}L वसूला गया। वार्षिक अनुमान: ₹{roi*12/100:.1f} करोड़।",
            },
            "report": {
                "English": "Morning PDF report: 3 critical zones, 7 theft alerts, peak 1,420 MW, ROI ₹18.4L. Click 'Generate Morning Report' in the sidebar to download.",
                "ಕನ್ನಡ": "ಮಾರ್ನಿಂಗ್ PDF ವರದಿ: 3 ಗಂಭೀರ ವಲಯಗಳು, 7 ಕಳ್ಳತನ ಎಚ್ಚರಿಕೆಗಳು, ಗರಿಷ್ಠ 1,420 MW, ROI ₹18.4L. ಡೌನ್‌ಲೋಡ್ ಮಾಡಲು ಸೈಡ್‌ಬಾರ್‌ನಲ್ಲಿ 'Generate Morning Report' ಕ್ಲಿಕ್ ಮಾಡಿ.",
                "हिंदी": "मॉर्निंग PDF रिपोर्ट: 3 महत्वपूर्ण क्षेत्र, 7 चोरी अलर्ट, पीक 1,420 MW, ROI ₹18.4L। डाउनलोड करने के लिए साइडबार में 'Generate Morning Report' पर क्लिक करें।",
            },
            "phase": {
                "English": "Phase imbalance is detected by comparing the standard deviation of a meter's consumption vs zone peers. Suspiciously flat current draw suggests a meter bypass or shunt.",
                "ಕನ್ನಡ": "ಫೇಸ್ ಅಸಮತೋಲನವನ್ನು ಮೀಟರ್ ಬಳಕೆಯ ಸ್ಥಿರತೆ ಮತ್ತು ವಲಯ ಸಹಚರರೊಂದಿಗೆ ಹೋಲಿಸಿ ಪತ್ತೆಹಾಕಲಾಗುತ್ತದೆ. ಸಂಶಯಾಸ್ಪದವಾಗಿ ಸಮತಟ್ಟಾದ ವಿದ್ಯುತ್ ಆಕರ್ಷಣೆ ಮೈಟರ್ ಬೈಪಾಸ್ ಅಥವಾ ಶಂಟ್ ಸೂಚಿಸುತ್ತದೆ.",
                "हिंदी": "चरण असंतुलन का पता मीटर की खपत के मानक विचलन की तुलना जोन साथियों से करके लगाया जाता है। संदेहास्पद रूप से सपाट वर्तमान ड्रॉ मीटर बायपास या शंट का संकेत देता है।",
            },
            "retrain": {
                "English": "Retraining runs every Sunday 11 PM via cron. Confirmed/False Alarm feedback is written to data/feedback_log.csv. The contamination parameter adjusts automatically based on confirmed-to-total ratio. Run manually: python engine/retrain.py --force",
                "ಕನ್ನಡ": "ಮರು-ತರಬೇತಿ ಪ್ರತಿ ಭಾನುವಾರ ರಾತ್ರಿ 11 ಗಂಟೆಗೆ ಕ್ರೋನ್ ಮೂಲಕ ನಡೆಯುತ್ತದೆ. ದೃಢೀಕರಿಸಿದ/ತಪ್ಪು ಎಚ್ಚರಿಕೆಯ ಪ್ರತಿಕ್ರಿಯೆಯನ್ನು data/feedback_log.csv ನಲ್ಲಿ ಲಾಗ್ ಮಾಡಲಾಗುತ್ತದೆ. ಸ್ಥಿತಿ ಮೆಟ್ಟಿಲು ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಹೊಂದಿಕೊಳ್ಳುತ್ತದೆ.",
                "हिंदी": "पुनः प्रशिक्षण हर रविवार रात 11 बजे क्रॉन के माध्यम से चलता है। पुष्टि/गलत अलार्म प्रतिक्रिया data/feedback_log.csv में लिखी जाती है। संदूषण पैरामीटर स्वचालित रूप से पुष्टि-से-कुल अनुपात के आधार पर समायोजित होता है।",
            },
            "default": {
                "English": "I can help with: grid load, theft alerts, transformer health, forecasts, ROI, phase imbalance, and model retraining.",
                "ಕನ್ನಡ": "ನಾನು ಸಹಾಯ ಮಾಡಬಲ್ಲೆ: ಲೋಡ್, ಕಳ್ಳತನ, ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್, ಮುನ್ಸೂಚನೆ, ROI, ಮತ್ತು ಮರು-ತರಬೇತಿ.",
                "हिंदी": "मैं मदद कर सकता हूं: लोड, चोरी, ट्रांसफार्मर, पूर्वानुमान, ROI, और पुनः प्रशिक्षण।",
            },
        }

        categories = [
            ("load", ["load", "grid", "power", "ಲೋಡ್", "ग्रिड", "लोड"]),
            ("theft", ["theft", "steal", "bypass", "ಕಳ್ಳತನ", "चोरी", "alert"]),
            ("transformer", ["transformer", "tx", "asset", "health", "ಟ್ರಾನ್ಸ್", "ट्रांसफार್ಮर"]),
            ("forecast", ["forecast", "predict", "peak", "tonight", "ಮುನ್ಸೂಚನೆ", "पूर्वानुमान"]),
            ("roi", ["roi", "revenue", "money", "recover", "ಆದಾಯ", "राजस्व"]),
            ("report", ["report", "pdf", "morning"]),
            ("phase", ["phase", "imbalance"]),
            ("retrain", ["retrain", "model", "sunday"]),
        ]

        resp = None
        for key, kws in categories:
            if any(w in low for w in kws):
                resp = response_map[key].get(lang, response_map[key]["English"])
                break
        if resp is None:
            resp = response_map["default"].get(lang, response_map["default"]["English"])

        with st.chat_message("assistant"):
            st.write(resp)
        st.session_state.chat_history.append({"role":"assistant","content":resp})
        st.markdown('<div id="chat-bottom"></div>', unsafe_allow_html=True)
        st.markdown("""
            <script>
                const el = document.getElementById('chat-bottom');
                if (el) { el.scrollIntoView({behavior:'smooth', block:'end'}); }
            </script>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: RETRAIN MODELS (Admin only)
# ─────────────────────────────────────────────────────────────────────────────
elif page == "🔄 Retrain Models":
    st.title(t["retrain_title"])
    if st.session_state.user_role != "Admin":
        st.warning("⚠️ Admin role required. Login with username=admin password=bescom2026")
        st.stop()

    st.info("Feedback from confirmed/dismissed alerts is logged here. "
            "Retraining adjusts model contamination rate based on confirmed case ratio. "
            "Auto-runs every Sunday 11 PM via cron.")

    log_p = os.path.join(os.path.dirname(__file__),"..","data","feedback_log.csv")
    if os.path.exists(log_p):
        fb   = pd.read_csv(log_p)
        conf = len(fb[fb["action"]=="CONFIRMED"])   if "action" in fb.columns else 0
        fa   = len(fb[fb["action"]=="FALSE_ALARM"])  if "action" in fb.columns else 0
        st.subheader(f"Feedback Log — {len(fb)} records")
        mc1,mc2,mc3 = st.columns(3)
        mc1.metric("Total Feedback",  len(fb))
        mc2.metric("Confirmed Theft", conf)
        mc3.metric("False Alarms",    fa)
        st.dataframe(fb.tail(30), use_container_width=True, hide_index=True)
        with open(log_p,"rb") as fh:
            st.download_button("⬇ Export Feedback CSV", fh, file_name="feedback_log.csv")
    else:
        st.info("No feedback yet. Confirm or dismiss alerts on the Theft Alerts page.")

    hist_p = os.path.join(os.path.dirname(__file__),"..","data","retrain_history.csv")
    if os.path.exists(hist_p):
        st.markdown("---")
        st.subheader("Retraining History")
        st.dataframe(pd.read_csv(hist_p), use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Manual Retrain Trigger")
    rc1, rc2 = st.columns(2)
    with rc1:
        force = st.checkbox("Force retrain (ignore feedback count)")
        if st.button("🔄 Run Retraining Now", type="primary"):
            with st.spinner("Retraining models..."):
                try:
                    sys.path.insert(0, os.path.join(os.path.dirname(__file__),".."))
                    from engine.retrain import run_retraining
                    result = run_retraining(force=force)
                    if result.get("status") == "SUCCESS":
                        st.success(f"✅ Done! Post-retrain alerts: {result.get('new_alerts_post_retrain',0)}")
                    elif result.get("status") == "skipped":
                        st.warning(f"Skipped: {result.get('reason')}. Enable Force to override.")
                    else:
                        st.info(str(result))
                except Exception as e:
                    st.error(f"Error: {e}")
    with rc2:
        st.markdown("""
        **Auto-schedule (cron — every Sunday 11 PM)**
        """)

if st.session_state.logged_in and page != "🤖 GRID Assistant":
    render_grid_assistant_fab()
