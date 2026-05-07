"""
GridMind — Morning PDF Report Generator (ReportLab)
"""
import os, sys
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    )
    from reportlab.lib.enums import TA_CENTER
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


def generate_morning_report(output_dir: str = None) -> str:
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    os.makedirs(output_dir, exist_ok=True)

    date_str  = datetime.now().strftime("%Y-%m-%d")
    filename  = f"gridmind_morning_report_{date_str}.pdf"
    filepath  = os.path.join(output_dir, filename)

    if not REPORTLAB_AVAILABLE:
        txt_path = filepath.replace(".pdf", ".txt")
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(_text_report())
        return txt_path

    # ── Colours ───────────────────────────────────────────────────────────────
    ACCENT   = colors.HexColor("#00d4ff")
    ACCENT2  = colors.HexColor("#7c3aed")
    RED      = colors.HexColor("#ef4444")
    AMBER    = colors.HexColor("#f59e0b")
    GREEN    = colors.HexColor("#10b981")
    GREY     = colors.HexColor("#94a3b8")
    WHITE    = colors.white
    SURFACE  = colors.HexColor("#111827")
    SURFACE2 = colors.HexColor("#1a2235")

    doc = SimpleDocTemplate(
        filepath, pagesize=A4,
        rightMargin=20*mm, leftMargin=20*mm,
        topMargin=15*mm,   bottomMargin=15*mm
    )

    def para(text, fname="Helvetica", fsize=9, color=GREY, align=None, bold=False):
        kwargs = dict(fontName=fname+("-Bold" if bold else ""), fontSize=fsize,
                      textColor=color, leading=fsize+5)
        if align:
            kwargs["alignment"] = align
        return Paragraph(text, ParagraphStyle("_", **kwargs))

    def table(data, col_widths, header_bg=ACCENT2):
        t = Table(data, colWidths=col_widths)
        style = [
            ("BACKGROUND",   (0,0),(-1,0), header_bg),
            ("TEXTCOLOR",    (0,0),(-1,0), WHITE),
            ("FONTNAME",     (0,0),(-1,0), "Helvetica-Bold"),
            ("FONTSIZE",     (0,0),(-1,0), 9),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[SURFACE, SURFACE2]),
            ("TEXTCOLOR",    (0,1),(-1,-1), GREY),
            ("FONTNAME",     (0,1),(-1,-1), "Helvetica"),
            ("FONTSIZE",     (0,1),(-1,-1), 9),
            ("GRID",         (0,0),(-1,-1), 0.4, colors.HexColor("#1f2d45")),
            ("TOPPADDING",   (0,0),(-1,-1), 5),
            ("BOTTOMPADDING",(0,0),(-1,-1), 5),
            ("LEFTPADDING",  (0,0),(-1,-1), 8),
        ]
        t.setStyle(TableStyle(style))
        return t

    story = []

    # Header
    story.append(para("⚡ GridMind", "Helvetica-Bold", 24, ACCENT))
    story.append(para("BESCOM Smart Meter Intelligence — Morning Situation Report", fsize=11, color=GREY))
    story.append(para(f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M IST')}  |  Team: Vision Elite", fsize=8))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=8))

    # KPI Summary
    story.append(para("Executive Summary", bold=True, fsize=13, color=WHITE))
    story.append(Spacer(1, 4))
    story.append(table(
        [
            ["Metric",              "Value",   "Status"],
            ["Meters Online",       "12,847",  "✓ Normal"],
            ["Active Theft Alerts", "7",       "⚠ Action Needed"],
            ["High Priority",       "3",       "🚨 Critical"],
            ["Grid Load",           "847 MW",  "82% capacity"],
            ["Revenue at Risk",     "₹8.2L",   "Pending inspection"],
            ["Revenue Recovered",   "₹18.4L",  "12 confirmed cases"],
            ["Transformers Critical","2",      "TX-01, TX-02"],
        ],
        [70*mm, 45*mm, 55*mm]
    ))
    story.append(Spacer(1, 6))

    # Top 3 Risk Zones
    story.append(para("Top 3 High-Risk Zones", bold=True, fsize=13, color=WHITE))
    story.append(Spacer(1, 4))
    story.append(table(
        [
            ["Zone",          "Load %", "Status",   "Action Required"],
            ["Koramangala",   "92%",    "CRITICAL", "Immediate load shedding"],
            ["BTM Layout",    "88%",    "HIGH",     "Lineman on standby"],
            ["Electronic City","79%",   "AMBER",    "Monitor — evening peak expected"],
        ],
        [50*mm, 22*mm, 28*mm, 70*mm],
        header_bg=RED
    ))
    story.append(Spacer(1, 6))

    # Top 3 Theft Suspects
    story.append(para("Top 3 Theft Suspects", bold=True, fsize=13, color=WHITE))
    story.append(Spacer(1, 4))
    story.append(table(
        [
            ["Meter ID",   "Zone",       "Drop %", "SHAP", "Risk (₹L)", "Sev."],
            ["KRM-2847",   "Koramangala","82%",    "94%",  "2.3",       "HIGH"],
            ["BTM-1133",   "BTM Layout", "75%",    "87%",  "1.8",       "HIGH"],
            ["IND-0492",   "Indiranagar","45%",    "73%",  "1.1",       "MEDIUM"],
        ],
        [30*mm, 35*mm, 20*mm, 20*mm, 22*mm, 23*mm],
        header_bg=ACCENT2
    ))
    story.append(Spacer(1, 6))

    # Demand Forecast
    story.append(para("Today's Demand Forecast", bold=True, fsize=13, color=WHITE))
    story.append(Spacer(1, 4))
    story.append(table(
        [
            ["Time Window",   "Predicted Load", "Risk",     "Action"],
            ["00:00–06:00",   "520–640 MW",     "NORMAL",   "No action required"],
            ["06:00–12:00",   "780–1020 MW",    "AMBER",    "Monitor transformer loads"],
            ["12:00–18:00",   "950–1080 MW",    "AMBER",    "Alert control room"],
            ["18:00–22:00",   "1200–1420 MW",   "CRITICAL", "Load shedding plan active"],
            ["22:00–00:00",   "1180–1350 MW",   "HIGH",     "Maintain protocol"],
        ],
        [35*mm, 38*mm, 24*mm, 73*mm],
        header_bg=colors.HexColor("#0f766e")
    ))
    story.append(Spacer(1, 6))

    # ROI Footer
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT2, spaceAfter=6))
    story.append(para(
        "ROI This Month: <b>₹18.4 Lakh recovered</b> from 12 confirmed cases. "
        "Estimated annual impact: <b>₹2.2 Crore</b>.",
        color=ACCENT, fsize=9
    ))
    story.append(Spacer(1, 4))
    story.append(para(
        "ಈ ತಿಂಗಳು ₹18.4 ಲಕ್ಷ ಆದಾಯ ಮರಳಿ ಪಡೆಯಲಾಗಿದೆ. 12 ದೃಢೀಕರಿಸಿದ ಕಳ್ಳತನ ಪ್ರಕರಣಗಳು.",
        color=GREEN, fsize=9
    ))
    story.append(Spacer(1, 4))
    story.append(para(
        "GridMind v1.0 | Team Vision Elite | Mathukumalli Sai Pranav",
        fsize=8, color=colors.HexColor("#475569"), align=TA_CENTER
    ))

    doc.build(story)
    return filepath


def _text_report() -> str:
    now = datetime.now().strftime("%d %B %Y, %H:%M IST")
    return f"""
GridMind — BESCOM Morning Situation Report
Generated: {now} | Team: Vision Elite
================================================
EXECUTIVE SUMMARY
Meters Online:          12,847
Active Theft Alerts:    7  (3 HIGH, 4 MEDIUM)
Grid Load:              847 MW (82% capacity)
Revenue at Risk:        ₹8.2L
Revenue Recovered:      ₹18.4L (12 confirmed cases)

TOP 3 HIGH-RISK ZONES
1. Koramangala     92%  CRITICAL   Immediate load shedding
2. BTM Layout      88%  HIGH       Lineman on standby
3. Electronic City 79%  AMBER      Monitor evening peak

TOP 3 THEFT SUSPECTS
1. KRM-2847  Koramangala  82% drop  SHAP:94%  ₹2.3L  HIGH
2. BTM-1133  BTM Layout   75% drop  SHAP:87%  ₹1.8L  HIGH
3. IND-0492  Indiranagar  45% drop  SHAP:73%  ₹1.1L  MEDIUM

DEMAND FORECAST
18:00-22:00  1200-1420 MW  CRITICAL  Load shedding plan active
Peak: 1,420 MW at 7-8 PM

ROI: ₹18.4L recovered | Annual projection: ₹2.2 Crore
"""