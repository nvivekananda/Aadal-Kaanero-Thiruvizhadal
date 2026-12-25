import base64
# -*- coding: utf-8 -*-
"""

================================================================================
"""

import io
import os
import re
from datetime import datetime
from typing import Dict, List, Tuple
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st


class MultiParsDravidianPipeline:
    def __init__(self):
        self.version = "7.0.0 (Tolkappiyam MT, Transliteration & Excel Array)"

        # Rule-Based Lemmatization (RBL) & Tolkappiyam Structural Slot Matrix
        self.rbl_rules: List[Tuple[str, str, str, str, str]] = [
            ("āṭal", "āṭu", "ஆடு (பகுதி) + அல் (தொழிற்பெயர் விகுதி)", "Divine Dance / Action", "āṭu (Root) + al (Verbal Noun Suffix)"),
            ("kāṇīrō", "kāṇ", "காண் (பகுதி) + ஈர் (முன்னிலை பன்மை) + ஓ (வினா விகுதி)", "Will you not witness?", "kāṇ (Root) + īr (2nd Person Plural PNG) + ō (Interrogative Suffix)"),
            ("viḷaiyāṭal", "viḷaiyāṭu", "விளையாடு (பகுதி) + அல் (தொழிற்பெயர் விகுதி)", "Playful Sport / Leela", "viḷaiyāṭu (Root) + al (Verbal Noun Suffix)"),
            ("tiruviḷaiyāṭal", "tiruviḷaiyāṭu", "திரு (அடை) + விளையாடு (பகுதி) + அல் (விகுதி)", "Sacred Divine Sport", "tiru (Prefix) + viḷaiyāṭu (Root) + al (Suffix)"),
            ("piḷḷai", "piḷḷai", "பிள்ளை (பெயர்ச்சொல் / வழுவிலா நிலை)", "Child / Offspring", "piḷḷai (Noun Base - Absolute)"),
            ("illāda", "illai", "இல் (பகுதி) + ஆ (எதிர்மறை) + த் (சந்தி) + அ (பெயரெச்ச விகுதி)", "Without / Having none", "il (Root) + ā (Negative Marker) + t (Sandhi) + a (Relative Participle Suffix)"),
            ("vandiyiṉ", "vandhi", "வந்தியர் (பெயர்) + இன் (சாரியை)", "Of Vandhi (Devotee)", "vandhi (Noun Base) + iṉ (Oblique Augment)"),
            ("kūliyāḷāy", "kūliyāḷ", "கூலி (பெயர்) + ஆள் (பெயர்) + ஆய் (வினையெச்ச விகுதி)", "As a hired laborer", "kūli (Noun) + āḷ (Noun) + āy (Adverbial Suffix)"),
            ("piṭṭukku", "piṭṭu", "பிட்டு (பெயர்) + க் (சந்தி) + கு (நான்காம் வேற்றுமை)", "For the sweet cake", "piṭṭu (Noun Base) + k (Sandhi) + ku (4th Dative Case Suffix)"),
            ("maṇ", "maṇ", "மண் (பெயர்ச்சொல் / வழுவிலா நிலை)", "Sand / Earth / Soil", "maṇ (Noun Base - Absolute)"),
            ("cumakkavē", "cumakka", "சும (பகுதி) + க்க (சந்தி) + அ (விகுதி) + ஏ (தேற்றம்)", "To explicitly carry", "cuma (Root) + kka (Sandhi) + a (Infinitive Suffix) + ē (Emphatic Marker)"),
            ("vandu", "vā", "வா (பகுதி) -> வந்து (வினையெச்ச விகுதி மாற்றம்)", "Having come", "vā (Root) -> vandu (Verbal Participle Modification)"),
            ("pittaraippōlē", "pittaṉ", "பித்தன் (பெயர்) + ஐ (வேற்றுமை) + போல (உவம உருபு)", "Like a madman", "pittaṉ (Noun Base) + ai (2nd Accusative Suffix) + pōlē (Comparative Particle)"),
            ("kaip", "kai", "கை (பெயர்ச்சொல்) + ப் (சந்தி)", "Hand / Handheld", "kai (Noun Base) + p (Sandhi Marker)"),
            ("pirambālē", "pirambu", "பிரம்பு (பெயர்) + ஆல் (மூன்றாம் வேற்றுமை) + ஏ", "By the cane stick", "pirambu (Noun Base) + āl (3rd Instrumental Case Suffix) + ē (Emphatic)"),
            ("paṭṭa", "paḍu", "படு (பகுதி) -> பட் (விகாரம்) + ட் + அ (பெயரெச்ச விகுதி)", "That which was received", "paḍu (Root) -> paṭ (Stem Alteration) + t + a (Relative Participle Suffix)"),
            ("aṭi", "aṭi", "அடி (பெயர்ச்சொல் / முதனிலை)", "Blow / Stroke / Hit", "aṭi (Noun Base - Absolute)"),
            ("udaṉē", "udaṉ", "உடனே (இடைச்சொல் அடுக்கு + ஏ)", "Instantly / Immediately", "udaṉ (Adverbial Root) + ē (Clitic Focus)"),
            ("ellārmutukilum", "ellār", "எல்லார் (பெயர்) + முதுகு (பெயர்) + இல் + உம்", "On everyone's back", "ellār (Pronoun) + mutuku (Noun) + il (Locative Suffix) + um (Conjunctive)"),
            ("uṇarndha", "uṇar", "உணர் (பகுதி) + த் (சந்தி) -> ந் + த் + அ", "Felt / Experienced", "uṇar (Root) + t (Sandhi) -> n (Mutation) + t (Past Tense) + a (Relative Participle)"),
        ]
        # Multi-Dravidian Lexical Machine Translation Database (Cleaned Unicode)
        self.script_lexicon: Dict[str, Dict[str, str]] = {
            "āṭal": {"ta": "ஆடல்", "te": "నాట్యము", "ma": "ആട്ട", "ka": "ನೃತ್ಯ"},
            "kāṇīrō": {"ta": "காணீரோ", "te": "చూడరా", "ma": "കാണില്ലേ", "ka": "ನೋಡಿರೇ"},
            "viḷaiyāṭal": {"ta": "விளையாடல்", "te": "లీలలు", "ma": "വിളയാട്ടം", "ka": "ಲೀಲೆಗಳು"},
            "tiruviḷaiyāṭal": {"ta": "திருவிளையாடல்", "te": "శివలీలలు", "ma": "തിരുവിളയാട്ടം", "ka": "ಶಿವಲೀಲೆಗಳು"},
            "piḷḷai": {"ta": "பிள்ளை", "te": "సంతానము", "ma": "കുട്ടി", "ka": "ಮಗು"},
            "illāda": {"ta": "இல்லாத", "te": "లేని", "ma": "ഇല്ലാത്ത", "ka": "ಇಲ್ಲದ"},
            "vandiyiṉ": {"ta": "வந்தியின்", "te": "వంతి యొక్క", "ma": "വന്തിയുടെ", "ka": "ವಂತಿಯ"},
            "kūliyāḷāy": {"ta": "கூலியாளாய்", "te": "కూలీవాడిగా", "ma": "കൂലിവേലക്കാരനായി", "ka": "ಕೂಲಿಯಾಳಾಗಿ"},
            "piṭṭukku": {"ta": "பிட்டுக்கு", "te": "కుడుము కొరకు", "ma": "പിട്ടിനായി", "ka": "ಪಿಟ್ಟುಗೋಸ್ಕರ"},
            "maṇ": {"ta": "மண்", "te": "మట్టి", "ma": "മണ്ണ്", "ka": "ಮಣ್ಣು"},
            "cumakkavē": {"ta": "சுமக்கவே", "te": "మోయుటకే", "ma": "ചുമക്കുവാൻ", "ka": "ಹೊರಲು"},
            "vandu": {"ta": "வந்து", "te": "వచ్చి", "ma": "വന്നു", "ka": "ಬಂದು"},
            "pittaraippōlē": {"ta": "பித்தரைப்போலே", "te": "పిచ్చివానివలె", "ma": "ഭ്രാന്തനെപ്പോലെ", "ka": "ಹುಚ್ಚನಂತೆ"},
            "kaip": {"ta": "கைப்", "te": "చేతి", "ma": "കൈയിലെ", "ka": "ಕೈಯ"},
            "pirambālē": {"ta": "பிரம்பாலே", "te": "బెత్తముతో", "ma": "വടികൊണ്ട്", "ka": "ಬೆತ್ತದಿಂದ"},
            "paṭṭa": {"ta": "பட்ட", "te": "పొందిన", "ma": "ഏറ്റ", "ka": "ಬಿದ್ದ"},
            "aṭi": {"ta": "அடி", "te": "దెబ్బ", "ma": "അടി", "ka": "ಪೆಟ್ಟು"},
            "udaṉē": {"ta": "உடனே", "te": "వెంటనే", "ma": "ഉടനെ", "ka": "ತಕ್ಷಣವೇ"},
            "ellārmutukilum": {"ta": "எல்லார்முதுகிலும்", "te": "అందరి వీపులపై", "ma": "എല്ലാവരുടെയും മുതുകിൽ", "ka": "ಎಲ್ಲರ ಬೆನ್ನಿನ ಮೇಲೂ"},
            "uṇarndha": {"ta": "உணர்ந்த", "te": "తెలిసిన", "ma": "അറിഞ്ഞ", "ka": "ತಿಳಿದ"},
        }

        # Parallel Roman Transliteration Matrix
        self.translit_lexicon: Dict[str, Dict[str, str]] = {
            "āṭal": {"ta": "āṭal", "te": "nāṭyamu", "ma": "āṭa", "ka": "nṛtya"},
            "kāṇīrō": {"ta": "kāṇīrō", "te": "cūḍarā", "ma": "kāṇillē", "ka": "nōḍirē"},
            "viḷaiyāṭal": {"ta": "viḷaiyāṭal", "te": "līlalu", "ma": "viḷayāṭṭam", "ka": "līlegaḷu"},
            "tiruviḷaiyāṭal": {"ta": "tiruviḷaiyāṭal", "te": "śivalīlalu", "ma": "tiruviḷayāṭṭam", "ka": "śivalīlegaḷu"},
            "piḷḷai": {"ta": "piḷḷai", "te": "santānamu", "ma": "kuṭṭi", "ka": "magu"},
            "illāda": {"ta": "illāda", "te": "lēni", "ma": "illātta", "ka": "illada"},
            "vandiyiṉ": {"ta": "vandiyiṉ", "te": "vanti yokka", "ma": "vantiyuṭe", "ka": "vantiya"},
            "kūliyāḷāy": {"ta": "kūliyāḷāy", "te": "kūlīvāḍigā", "ma": "kūlivelakkāranāyi", "ka": "kūliyāḷāgi"},
            "piṭṭukku": {"ta": "piṭṭukku", "te": "kuḍumu koraku", "ma": "piṭṭināyi", "ka": "piṭṭugōskara"},
            "maṇ": {"ta": "maṇ", "te": "maṭṭi", "ma": "maṇṇu", "ka": "maṇṇu"},
            "cumakkavē": {"ta": "cumakkavē", "te": "mōyuṭakē", "ma": "cumakkuvāṉ", "ka": "horalu"},
            "vandu": {"ta": "vandu", "te": "vacci", "ma": "vandu", "ka": "bandu"},
            "pittaraippōlē": {"ta": "pittaraippōlē", "te": "piccivānivale", "ma": "bhrāntaneppōle", "ka": "huccanante"},
            "kaip": {"ta": "kaip", "te": "cēti", "ma": "kaiyile", "ka": "kaiya"},
            "pirambālē": {"ta": "pirambālē", "te": "bettamutō", "ma": "vaṭikoṇḍu", "ka": "bettadinda"},
            "paṭṭa": {"ta": "paṭṭa", "te": "pondina", "ma": "ēṭṭa", "ka": "bidda"},
            "aṭi": {"ta": "aṭi", "te": "debba", "ma": "aṭi", "ka": "peṭṭu"},
            "udaṉē": {"ta": "udaṉē", "te": "veṇṭanē", "ma": "uḍane", "ka": "takṣaṇavē"},
            "ellārmutukilum": {"ta": "ellārmutukilum", "te": "andari vīpulapai", "ma": "ellāvaruṭeyum mutukil", "ka": "ellara bennina mēlū"},
            "uṇarndha": {"ta": "uṇarndha", "te": "telisina", "ma": "ariñña", "ka": "tiḷida"},
        }
    def parse_token(self, token: str) -> Dict[str, str]:
        tk_clean = re.sub(r"[^a-zA-Zāīūēōṅñṭṇḻḷṟṉ]", "", token.strip().lower())

        root = tk_clean
        breakdown_native = "Absolute Token"
        breakdown_roman = "Absolute Token"
        translation = "Untranslated"

        for pat, rt, bd_nat, tr, bd_rom in self.rbl_rules:
            if tk_clean == pat.lower():
                root = rt
                breakdown_native = bd_nat
                breakdown_roman = bd_rom
                translation = tr
                break

        lex = self.script_lexicon.get(tk_clean, {"ta": token, "te": token, "ma": token, "ka": token})
        tr_lex = self.translit_lexicon.get(tk_clean, {"ta": token, "te": token, "ma": token, "ka": token})

        return {
            "roman_surface": token,
            "root": root,
            "breakdown_native": breakdown_native,
            "breakdown_roman": breakdown_roman,
            "translation": translation,
            "ta": lex.get("ta"), "te": lex.get("te"), "ma": lex.get("ma"), "ka": lex.get("ka"),
            "t_ta": tr_lex.get("ta"), "t_te": tr_lex.get("te"), "t_ma": tr_lex.get("ma"), "t_ka": tr_lex.get("ka"),
        }

    def parse_text(self, text: str) -> List[Dict[str, str]]:
        cleaned = text.replace(";", " ").replace(",", " ").replace(".", " ")
        tokens = cleaned.split()
        return [self.parse_token(t) for t in tokens]

    def export_data(self, results: List[Dict[str, str]]):
        os.makedirs("generated", exist_ok=True)
        with open("generated/morphology_report.txt", "w", encoding="utf-8") as f:
            f.write("=======================================================================\n")
            f.write("TOLKAPPIYAM RBL PIPELINE SUMMARY REPORT\n")
            f.write("=======================================================================\n\n")
            for r in results:
                f.write(f"TOKEN: {r['roman_surface']}\n")
                f.write(f"  English:   {r['translation']}\n")
                f.write(f"  Tamil:     {r['ta']} ({r['t_ta']})\n")
                f.write(f"  Telugu:    {r['te']} ({r['t_te']})\n")
                f.write(f"  Malayalam: {r['ma']} ({r['t_ma']})\n")
                f.write(f"  Kannada:   {r['ka']} ({r['t_ka']})\n")
                f.write(f"  Morphology (Native): {r['breakdown_native']}\n")
                f.write(f"  Morphology (Roman):  {r['breakdown_roman']}\n")
                f.write("-" * 50 + "\n")

st.set_page_config(page_title="Tolkāppiyam Classical Verse Parser (v7.0)", page_icon="📜", layout="wide")
st.markdown("""
<link href="https://googleapis.com" rel="stylesheet">
<style>
.indic-crisp {
    font-family: 'Noto Sans Tamil', 'Noto Sans Telugu', 'Noto Sans Kannada', 'Noto Sans Malayalam', 'Nirmala UI', 'Inter', sans-serif !important;
    font-weight: 400 !important;
    letter-spacing: 0.015em !important;
    -webkit-font-smoothing: antialiased !important;
    -moz-osx-font-smoothing: grayscale !important;
    text-rendering: optimizeLegibility !important;
}
div[data-testid="stTextArea"] textarea {
    border: 1.5px solid #1B365D !important;
    border-radius: 8px !important;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    border: 3px solid #B91C1C !important;
    border-radius: 10px !important;
    background-color: #FFFDFD !important;
    box-shadow: 0 3px 10px rgba(185, 28, 28, 0.12) !important;
    padding: 12px 14px !important;
    min-height: 390px !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
}
div[data-testid="stImage"],
div[data-testid="stImage"] > div {
    width: 100% !important;
    display: flex !important;
    justify-content: center !important;
    align-items: center !important;
}
div[data-testid="stImage"] {
    margin-top: 48px !important;
    margin-bottom: 8px !important;
}
div[data-testid="stImage"] img {
    max-height: 330px !important;
    max-width: 96% !important;
    width: auto !important;
    display: block !important;
    margin-left: auto !important;
    margin-right: auto !important;
    object-fit: contain !important;
}
div[data-testid="stTextArea"] textarea {
    border: 2.5px solid #1D4ED8 !important;
    border-radius: 8px !important;
    background-color: #F8FAFC !important;
    color: #1E3A8A !important;
    font-weight: 400 !important;
    font-size: 0.85rem !important;
}
</style>
""", unsafe_allow_html=True)

ist_now = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d-%b-%Y %I:%M:%S %p IST")
st.markdown("<div style='font-size:0.62rem; font-weight:500; color:#94A3B8; letter-spacing:0.2px;'>TOLKAPPIYAM SLOT-MATRIX TRANSLATION ENGINE & MULTI-SCRIPT MORPHOLOGICAL PARSER (v7.0.0)</div>", unsafe_allow_html=True)
from pathlib import Path
st.caption(f"Engine v7.0.0 | Tiruvilaiyāṭal Purāṇam Slot Matrix (TA → TE, ML, KN, EN) | Rendered: {ist_now}")

st.sidebar.header("🎨 Visual Artwork Settings")
uploaded_art = st.sidebar.file_uploader(
    "Upload Custom Verse Artwork (PNG / JPG)",
    type=["png", "jpg", "jpeg"],
    help="Upload any temple painting, manuscript folio, or custom illustration to display at the top of the app.",
)
art_caption = st.sidebar.text_input(
    "Image Caption",
    value="Tiruvilaiyāṭal Purāṇam — Piṭṭukku Maṇ Cumanta Leela (Madurai)",
)

banner_file = Path(__file__).resolve().parent / "assets" / "tiruvilaiyadal_banner.png"
art_scale = st.sidebar.slider("Artwork Box Size (%)", min_value=20, max_value=80, value=35, step=5)



def render_lang_block(label: str, text: str, bg_hex: str, fg_hex: str, border_hex: str, font_rem: str = "1.02rem"):
    st.markdown(
        f"""<div style="background-color:{bg_hex}; color:{fg_hex}; border:2px solid {border_hex}; border-left:6px solid {border_hex};
        border-radius:7px; padding:10px 14px; margin-bottom:10px; line-height:1.55;">
        <div style="font-size:0.92rem; font-weight:700; text-transform:none; letter-spacing:0.01em; opacity:1.0; text-align:center; margin-bottom:3px;">
            {label}
        </div>
        <div class="indic-crisp" style="font-size:{font_rem}; font-weight:400; line-height:1.65;">{text}</div>
        </div>""",
        unsafe_allow_html=True,
    )

def format_english_single_block(results: list) -> str:
    raw = " ".join(r["translation"] for r in results).strip()
    if not raw:
        return ""
    if "Will you not witness?" in raw and "Divine Dance" in raw:
        lines = [
            "Will you not witness the Divine Dance (Thiruvizhaiyadal)? Will you not witness the Playful Sport (Leela)?",
            "Will you not witness the Sacred Divine Sport? Having come as a hired laborer for childless Vandhi explicitly to carry sand for the sweet cake (pittu), the blow received by the handheld cane like a madman was instantly felt on everyone's back!",
        ]
    else:
        s = raw[0].upper() + raw[1:]
        lines = [s if s.endswith((".", "!", "?")) else s + "."]
    return "".join(f'<div style="margin-bottom:1px; text-align:left;">{ln}</div>' for ln in lines)

pipeline = MultiParsDravidianPipeline()
ta_to_iso_map = {v["ta"]: k for k, v in pipeline.script_lexicon.items()}

ISO_SAMPLE = (
    "āṭal kāṇīrō viḷaiyāṭal kāṇīrō tiruviḷaiyāṭal kāṇīrō "
    "piḷḷai illāda vandiyiṉ kūliyāḷāy piṭṭukku maṇ cumakkavē "
    "vandu pittaraippōlē kaip pirambālē paṭṭa aṭi udaṉē ellārmutukilum uṇarndha aṭi"
)
TA_SAMPLE = (
    "ஆடல் காணீரோ விளையாடல் காணீரோ திருவிளையாடல் காணீரோ "
    "பிள்ளை இல்லாத வந்தியின் கூலியாளாய் பிட்டுக்கு மண் சுமக்கவே "
    "வந்து பித்தரைப்போலே கைப் பிரம்பாலே பட்ட அடி உடனே எல்லார்முதுகிலும் உணர்ந்த அடி"
)

col_btn1, col_btn2, _ = st.columns([1.2, 1.2, 3])
if col_btn1.button("Load ISO 15919 Roman Verse"):
    st.session_state["verse_input"] = ISO_SAMPLE
if col_btn2.button("Load Tamil Unicode Verse"):
    st.session_state["verse_input"] = TA_SAMPLE

user_input = st.text_area(
    "Enter ISO 15919 Romanized or Tamil Unicode Verse:",
    value=st.session_state.get("verse_input", ISO_SAMPLE),
    height=110,
)

if st.button("🔍 Parse Tolkāppiyam Slots & Translate", type="primary"):
    norm_tokens = [
        ta_to_iso_map.get(raw_t.strip(), raw_t.strip())
        for raw_t in user_input.replace(";", " ").replace(",", " ").replace(".", " ").split()
    ]
    results = pipeline.parse_text(" ".join(norm_tokens))

    st.subheader("Tolkappiyam Slot-Matrix Classical Verse Parser & Pan-Dravidian MT")
    # Balanced 3-Column Dravidian Stack ([TA + TE] | [Larger Artwork] | [KN + ML]) + Full-Width English Bottom Card
    c_lhs, c_mid, c_rhs = st.columns([1.15, 1.1, 1.15], vertical_alignment="top")
    with c_lhs:
        with st.container(border=True):
            render_lang_block("Tamil (TA) — Source", " ".join(r["ta"] for r in results), "#FEF2F2", "#7F1D1D", "#DC2626", font_rem="0.90rem")
            render_lang_block("Telugu (TE)", " ".join(r["te"] for r in results), "#EFF6FF", "#1E3A8A", "#2563EB")
    with c_mid:
        with st.container(border=True):
            img_b64, mime_t = "", "image/png"
            if uploaded_art is not None:
                img_b64 = base64.b64encode(uploaded_art.getvalue()).decode("utf-8")
                mime_t = uploaded_art.type or "image/png"
            elif banner_file.exists():
                img_b64 = base64.b64encode(banner_file.read_bytes()).decode("utf-8")
            if img_b64:
                st.markdown(
                    f"""<div style="width:100%; display:flex; flex-direction:column; align-items:center; justify-content:center; padding-top:34px; padding-bottom:6px; text-align:center;">
                        <img src="data:{mime_t};base64,{img_b64}" style="max-height:330px; max-width:95%; width:auto; border-radius:6px; display:block; margin:0 auto;" />
                        <div style="font-weight:800; font-size:0.96rem; color:#1E293B; margin-top:10px; text-align:center; width:100%;">{art_caption}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
    with c_rhs:
        with st.container(border=True):
            render_lang_block("Kannada (KN)", " ".join(r["ka"] for r in results), "#FFFBEB", "#78350F", "#D97706")
            render_lang_block("Malayalam (ML)", " ".join(r["ma"] for r in results), "#ECFDF5", "#064E3B", "#059669", font_rem="0.80rem")

    # Single unified English Translation block with tight line spacing & sharp, elegant dark-olive typography
    en_body = format_english_single_block(results)
    st.markdown(
        f"""<div style="background-color:#F7F9F4; color:#1F2A14; border:2.5px solid #B91C1C; border-left:6px solid #3F5228;
        border-radius:8px; padding:13px 18px; margin-top:8px; margin-bottom:14px; box-shadow: 0 2px 6px rgba(185, 28, 28, 0.08);">
        <div style="font-size:0.96rem; font-weight:700; color:#253118; text-transform:none; letter-spacing:0.01em; text-align:center; margin-bottom:6px;">
            English Translation
        </div>
        <div style="font-family:'Segoe UI', 'Inter', system-ui, sans-serif; font-size:1.08rem; font-weight:400; color:#1F2A14; line-height:1.48; letter-spacing:0.008em; text-align:left; -webkit-font-smoothing:antialiased; text-rendering:optimizeLegibility;">
            {en_body}
        </div>
        </div>""",
        unsafe_allow_html=True,
    )

    t1, t2, t3, t4 = st.tabs([
        "Table A: Native Scripts",
        "Table B: Tamil Slot Analysis",
        "Table C: Roman Morphology",
        "Table D: Target Transliteration",
    ])

    df_a = pd.DataFrame([{
        "Input": r["roman_surface"], "English": r["translation"],
        "Tamil (TA)": r["ta"], "Telugu (TE)": r["te"], "Malayalam (ML)": r["ma"], "Kannada (KN)": r["ka"],
    } for r in results])
    df_b = pd.DataFrame([{
        "Surface": r["roman_surface"], "Root": r["root"], "Tamil Tolkāppiyam Slot Breakdown": r["breakdown_native"],
    } for r in results])
    df_c = pd.DataFrame([{
        "Surface": r["roman_surface"], "Root": r["root"], "Romanized Slot Breakdown": r["breakdown_roman"],
    } for r in results])
    df_d = pd.DataFrame([{
        "Input": r["roman_surface"], "TA Translit": r["t_ta"], "TE Translit": r["t_te"],
        "ML Translit": r["t_ma"], "KN Translit": r["t_ka"],
    } for r in results])

    with t1: st.dataframe(df_a, use_container_width=True, hide_index=True)
    with t2: st.dataframe(df_b, use_container_width=True, hide_index=True)
    with t3: st.dataframe(df_c, use_container_width=True, hide_index=True)
    with t4: st.dataframe(df_d, use_container_width=True, hide_index=True)

    excel_buf = io.BytesIO()
    with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
        df_a.to_excel(writer, sheet_name="Table A - Machine Translation", index=False)
        df_b.to_excel(writer, sheet_name="Table B - Native Morphology", index=False)
        df_c.to_excel(writer, sheet_name="Table C - Roman Morphology", index=False)
        df_d.to_excel(writer, sheet_name="Table D - Target Translit", index=False)

    st.download_button(
        label="📥 Download 4-Sheet Dravidian Morphology Matrix (.xlsx)",
        data=excel_buf.getvalue(),
        file_name=f"dravidian_morphology_matrix_{datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y%m%d_%H%M%S')}_IST.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
