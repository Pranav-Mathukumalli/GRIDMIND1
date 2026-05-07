"""
GridMind — Trilingual Translator (EN / KN / HI)
Uses static dictionary first, googletrans as fallback.
"""

STATIC = {
    "en_kn": {
        "Meter bypass suspected":    "ಮೀಟರ್ ಬೈಪಾಸ್ ಅನುಮಾನ",
        "Revenue at risk":           "ಆದಾಯ ಅಪಾಯದಲ್ಲಿದೆ",
        "Urgent inspection required":"ತ್ವರಿತ ತಪಾಸಣೆ ಅಗತ್ಯ",
        "High priority":             "ಹೆಚ್ಚಿನ ಆದ್ಯತೆ",
        "Confirmed theft":           "ದೃಢೀಕರಿಸಿದ ಕಳ್ಳತನ",
        "False alarm":               "ತಪ್ಪು ಎಚ್ಚರಿಕೆ",
        "Critical":                  "ಗಂಭೀರ",
        "Warning":                   "ಎಚ್ಚರಿಕೆ",
        "Normal":                    "ಸಾಮಾನ್ಯ",
        "Theft alert":               "ಕಳ್ಳತನ ಎಚ್ಚರಿಕೆ",
        "Demand forecast":           "ಬೇಡಿಕೆ ಮುನ್ಸೂಚನೆ",
        "Inspector dispatched":      "ತಪಾಸಕರನ್ನು ಕಳುಹಿಸಲಾಗಿದೆ",
    },
    "en_hi": {
        "Meter bypass suspected":    "मीटर बायपास का संदेह",
        "Revenue at risk":           "राजस्व जोखिम में",
        "Urgent inspection required":"तत्काल निरीक्षण आवश्यक",
        "High priority":             "उच्च प्राथमिकता",
        "Confirmed theft":           "पुष्टि की गई चोरी",
        "False alarm":               "झूठा अलार्म",
        "Critical":                  "गंभीर",
        "Warning":                   "चेतावनी",
        "Normal":                    "सामान्य",
        "Theft alert":               "चोरी अलर्ट",
        "Demand forecast":           "मांग पूर्वानुमान",
        "Inspector dispatched":      "निरीक्षक भेजा गया",
    }
}


def translate_text(text: str, target_lang: str = "kn") -> str:
    key = f"en_{target_lang}"
    if key in STATIC and text in STATIC[key]:
        return STATIC[key][text]
    return text


def build_sms_alert(meter_id: str, zone: str, risk_lakh: float, lang: str = "kn") -> str:
    if lang == "kn":
        return (
            f"ಪ್ರಿಯ ಲೈನ್‌ಮ್ಯಾನ್,\n"
            f"ತ್ವರಿತ ತಪಾಸಣೆ ಅಗತ್ಯ:\n"
            f"ಮೀಟರ್ #{meter_id}\n"
            f"ಝೋನ್: {zone}\n"
            f"ಅನುಮಾನ: ಮೀಟರ್ ಬೈಪಾಸ್\n"
            f"ಅಪಾಯ: ₹{risk_lakh:.1f} ಲಕ್ಷ\n"
            f"— GridMind BESCOM"
        )
    elif lang == "hi":
        return (
            f"प्रिय लाइनमैन,\n"
            f"तत्काल निरीक्षण आवश्यक:\n"
            f"मीटर #{meter_id}\n"
            f"ज़ोन: {zone}\n"
            f"संदेह: मीटर बायपास\n"
            f"जोखिम: ₹{risk_lakh:.1f} लाख\n"
            f"— GridMind BESCOM"
        )
    else:
        return (
            f"Dear Lineman,\n"
            f"Urgent inspection required:\n"
            f"Meter #{meter_id} | Zone: {zone}\n"
            f"Suspected: Meter Bypass\n"
            f"Revenue at risk: ₹{risk_lakh:.1f}L\n"
            f"— GridMind BESCOM"
        )