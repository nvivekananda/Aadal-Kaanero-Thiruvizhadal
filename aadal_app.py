 # -*- coding: utf-8 -*-
"""
STREAMLIT APP: TOLKAPPIYAM SLOT-MATRIX & MULTI-SCRIPT MORPHOLOGICAL PARSER
(Aadal Kanero - Pittukku Mann Sumanthathu - Thiruvilaiyadal Puranam)
Generated: 2026-12-06 12:52:00 IST | Version: 7.2.0 (Compact Windows UI)
"""

import re
import os
import io
import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw, ImageFont
from typing import List, Dict, Tuple
from typing import List, Dict, Tuple  # <--- KEEP THIS LINE!
try:
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

# ==============================================================================
# CONFIGURATION & IMAGE PATH (PLACE 'pittukku_mann.jpg' IN SAME FOLDER OR EDIT PATH)
# ==============================================================================
PIPELINE_TITLE = "Tolkappiyam Slot-Matrix & Multi-Script Parser (Aadal Kanero - Pittukku Mann Sumanthathu - Thiruvilaiyadal Puranam)"
PIPELINE_TIMESTAMP = "2026-12-06 12:52:00 IST"
DEFAULT_IMAGE_PATH = r"pittukku_mann.jpg"

st.set_page_config(page_title="Aadal Kanero — Tolkappiyam Parser", page_icon="🕉️", layout="wide")

# Rule-Based Lemmatization (RBL) & Tolkappiyam Structural Slot Matrix
RBL_RULES: List[Tuple[str, str, str, str, str]] = [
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
    ("uṇarndha", "uṇar", "உணர் (பகுதி) + த் (சந்தி) -> ந் + த் + அ", "Felt / Experienced", "uṇar (Root) + t (Sandhi) -> n (Mutation) + t (Past Tense) + a (Relative Participle)")
]
# Multi-Dravidian Lexical Machine Translation Database
SCRIPT_LEXICON: Dict[str, Dict[str, str]] = {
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
    "pittaraippōlē": {"ta": "பித்தனைப்போலே", "te": "పిచ్చివానివలె", "ma": "ഭ്രാന്തനെപ്പോലെ", "ka": "ಹುಚ್ಚನಂತೆ"},
    "kaip": {"ta": "கைப்", "te": "చేతి", "ma": "കൈയിലെ", "ka": "ಕೈಯ"},
    "pirambālē": {"ta": "பிரம்பாலே", "te": "బెత్తముతో", "ma": "വടികൊണ്ട്", "ka": "ಬೆತ್ತದಿಂದ"},
    "paṭṭa": {"ta": "பட்ட", "te": "పొందిన", "ma": "ഏറ്റ", "ka": "ಬಿದ್ದ"},
    "aṭi": {"ta": "அடி", "te": "దెబ్బ", "ma": "അടി", "ka": "ಪೆಟ್ಟು"},
    "udaṉē": {"ta": "உடனே", "te": "వెంటనే", "ma": "ഉടനെ", "ka": "ತಕ್ಷಣವೇ"},
    "ellārmutukilum": {"ta": "எல்லார்முதுகிலும்", "te": "అందరి వీపులపై", "ma": "എല്ലാവരുടെയും മുതുകിൽ", "ka": "ಎಲ್ಲರ ಬೆನ್ನಿನ ಮೇಲೂ"},
    "uṇarndha": {"ta": "உணர்ந்த", "te": "తెలిసిన", "ma": "അറിഞ്ഞ", "ka": "ತಿಳಿದ"}
}

# Parallel Roman Transliteration Matrix
TRANSLIT_LEXICON: Dict[str, Dict[str, str]] = {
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
    "uṇarndha": {"ta": "uṇarndha", "te": "telisina", "ma": "ariñña", "ka": "tiḷida"}
}

# Plain-ASCII Phonetic Aliases (supports 'aadal Kanero')
PHONETIC_ALIASES: Dict[str, str] = {
    "aadal": "āṭal", "adal": "āṭal", "kanero": "kāṇīrō", "kaaniro": "kāṇīrō", "kaniro": "kāṇīrō",
    "vilaiyadal": "viḷaiyāṭal", "vilayadal": "viḷaiyāṭal", "thiruvilaiyadal": "tiruviḷaiyāṭal",
    "tiruvilaiyadal": "tiruviḷaiyāṭal", "pillai": "piḷḷai", "illada": "illāda", "illaadha": "illāda",
    "vandhiyin": "vandiyiṉ", "vandiyin": "vandiyiṉ", "kooliyalaay": "kūliyāḷāy", "kuliyalay": "kūliyāḷāy",
    "pittukku": "piṭṭukku", "mann": "maṇ", "man": "maṇ", "sumakkave": "cumakkavē",
    "cumakkave": "cumakkavē", "vandhu": "vandu", "pittaraippole": "pittaraippōlē",
    "pirambale": "pirambālē", "patta": "paṭṭa", "adi": "aṭi", "udane": "udaṉē",
    "ellarmutukilum": "ellārmutukilum", "unarndha": "uṇarndha"
}
def create_episode_banner_image() -> Image.Image:
    """Compact temple-style visual banner sized cleanly for Windows screens."""
    width, height = 760, 145
    img = Image.new("RGB", (width, height), color=(24, 39, 86))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, width, 7], fill=(217, 119, 6))
    draw.rectangle([0, height - 7, width, height], fill=(217, 119, 6))
    draw.rectangle([12, 14, width - 12, height - 14], outline=(251, 191, 36), width=2)
    try:
        font_lg = ImageFont.truetype("C:/Windows/Fonts/NirmalaB.ttf", 18)
        font_md = ImageFont.truetype("C:/Windows/Fonts/Nirmala.ttf", 13)
        font_sm = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 11)
    except Exception:
        font_lg = font_md = font_sm = ImageFont.load_default()
    draw.text((26, 22), "THIRUVILAIYADAL PURANAM — PITTUKKU MANN SUMANDHADHU", fill=(253, 224, 71), font=font_sm)
    draw.text((26, 44), "ஆடல் காணீரோ விளையாடல் காணீரோ திருவிளையாடல் காணீரோ", fill=(255, 255, 255), font=font_lg)
    draw.text((26, 80), "Aadal Kanero • Tolkappiyam Slot-Matrix & Multi-Dravidian Morphological Parser", fill=(191, 219, 254), font=font_md)
    draw.text((26, 108), f"Generated: {PIPELINE_TIMESTAMP}  |  Tamil • Telugu • Malayalam • Kannada • English", fill=(253, 186, 116), font=font_sm)
    return img

def parse_passage(text: str) -> List[Dict[str, str]]:
    tokens = text.replace(";", " ").replace(",", " ").replace(".", " ").split()
    results = []
    for token in tokens:
        tk_raw = re.sub(r'[^a-zA-Zāīūēōṅñṭṇḻḷṟṉ]', '', token.strip().lower())
        tk_clean = PHONETIC_ALIASES.get(tk_raw, tk_raw)
        root, bd_nat, bd_rom, tr = tk_clean, "Absolute Token", "Absolute Token", "Untranslated"
        for pat, rt, nat, eng, rom in RBL_RULES:
            if tk_clean == pat.lower():
                root, bd_nat, bd_rom, tr = rt, nat, rom, eng
                break
        lex = SCRIPT_LEXICON.get(tk_clean, {"ta": token, "te": token, "ma": token, "ka": token})
        tr_lex = TRANSLIT_LEXICON.get(tk_clean, {"ta": token, "te": token, "ma": token, "ka": token})
        results.append({
            "roman_surface": token, "root": root,
            "breakdown_native": bd_nat, "breakdown_roman": bd_rom, "translation": tr,
            "ta": lex["ta"], "te": lex["te"], "ma": lex["ma"], "ka": lex["ka"],
            "t_ta": tr_lex["ta"], "t_te": tr_lex["te"], "t_ma": tr_lex["ma"], "t_ka": tr_lex["ka"]
        })
    return results

def build_excel_bytes(dfs_map: Dict[str, pd.DataFrame]) -> bytes:
    output = io.BytesIO()
    header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
    header_font = Font(name="Nirmala UI", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Nirmala UI", size=10)
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for sheet_name, df in dfs_map.items():
            df.to_excel(writer, sheet_name=sheet_name, index=False)
            ws = writer.sheets[sheet_name]
            ws.freeze_panes = "A2"
            ws.row_dimensions[1].height = 24
            for col_idx in range(1, len(df.columns) + 1):
                c = ws.cell(row=1, column=col_idx)
                c.fill, c.font = header_fill, header_font
                c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            for col_idx, col_name in enumerate(df.columns, start=1):
                col_letter = get_column_letter(col_idx)
                max_len = len(str(col_name))
                for row_idx in range(2, len(df) + 2):
                    cell = ws.cell(row=row_idx, column=col_idx)
                    val = str(cell.value or "")
                    cell.font = body_font
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                    max_len = max(max_len, len(val))
                ws.column_dimensions[col_letter].width = min(max(max_len * 1.2 + 4, 15), 60)
            for row_idx in range(2, len(df) + 2):
                max_lines = 1
                for col_idx in range(1, len(df.columns) + 1):
                    val = str(ws.cell(row=row_idx, column=col_idx).value or "")
                    col_w = ws.column_dimensions[get_column_letter(col_idx)].width or 20
                    max_lines = max(max_lines, max(1, int(len(val) / (col_w * 0.85)) + 1))
                ws.row_dimensions[row_idx].height = max(20, max_lines * 16)
    return output.getvalue()
# # Compact CSS + Print-Safe Media Rules so PDF printing never clips rows
import base64

# Compact CSS + Print-Safe Media Rules so PDF printing never clips rows or images
st.markdown("""
<style>
  .block-container { padding-top: 1.2rem; padding-bottom: 1.5rem; max-width: 1150px; }
  .compact-title { font-size: 1.22rem; font-weight: 700; color: #0f172a; margin-bottom: 0.15rem; line-height: 1.3; }
  .compact-sub { font-size: 0.82rem; color: #475569; margin-bottom: 0.8rem; }
  .section-hdr { font-size: 1.0rem; font-weight: 700; color: #1e3a8a; margin-top: 0.9rem; margin-bottom: 0.4rem; }
  .stAlert p { font-size: 0.88rem !important; line-height: 1.45 !important; }
  textarea { font-size: 0.88rem !important; }

  @media print {
    [data-testid="stSidebar"], [data-testid="stToolbar"], .stDownloadButton, .stTabs [role="tablist"] {
      display: none !important;
    }
    .block-container { max-width: 100% !important; padding: 0 !important; }
    * { overflow: visible !important; max-height: none !important; }
    table { page-break-inside: auto; font-size: 10pt !important; }
    tr { page-break-inside: avoid; page-break-after: auto; }
  }
</style>
""", unsafe_allow_html=True)

st.markdown(f'<div class="compact-title">{PIPELINE_TITLE}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="compact-sub">Generated: {PIPELINE_TIMESTAMP} | Interactive Dravidian Morphological & Machine Translation Workbench</div>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### 🖼️ Episode Image Controls")
    custom_path = st.text_input("Local Windows Image Path:", value=DEFAULT_IMAGE_PATH)
    uploaded_img = st.file_uploader("Or upload image file:", type=["png", "jpg", "jpeg", "webp"])
    img_width = st.slider("Image Display Width (px):", min_value=280, max_value=760, value=480, step=20)
    st.divider()
    st.markdown("### 🖨️ PDF / Print Mode")
    pdf_print_mode = st.checkbox("Expand all tables for PDF printing (no scrollbars)", value=False)
    st.divider()
    st.markdown("### 💾 Local Windows Export")
    save_local = st.checkbox("Save files to local Windows folder", value=True)
    local_dir = st.text_input("Output Folder:", value=os.path.abspath("generated"))

# Resolve active image bytes & Base64 data URI for both Streamlit display and HTML export
if uploaded_img is not None:
    raw_img_bytes = uploaded_img.getvalue()
    mime_type = uploaded_img.type or "image/png"
    img_caption = "Thiruvilaiyadal Puranam — Pittukku Mann Sumandhadhu"
    display_source = raw_img_bytes
elif custom_path and os.path.exists(custom_path):
    with open(custom_path, "rb") as img_f:
        raw_img_bytes = img_f.read()
    ext = os.path.splitext(custom_path)[1].lower().lstrip(".")
    mime_type = f"image/{'jpeg' if ext in ('jpg', 'jpeg') else ext or 'png'}"
    img_caption = f"Thiruvilaiyadal Puranam ({os.path.basename(custom_path)})"
    display_source = raw_img_bytes
else:
    banner_pil = create_episode_banner_image()
    buf = io.BytesIO()
    banner_pil.save(buf, format="PNG")
    raw_img_bytes = buf.getvalue()
    mime_type = "image/png"
    img_caption = "Default Banner (pittukku_mann.jpg)"
    display_source = raw_img_bytes

img_b64 = base64.b64encode(raw_img_bytes).decode("utf-8")
img_data_uri = f"data:{mime_type};base64,{img_b64}"

col_img, col_inp = st.columns([1.05, 1.25])

with col_img:
    st.image(display_source, caption=img_caption, width=img_width)

default_passage = (
    "āṭal kāṇīrō viḷaiyāṭal kāṇīrō tiruviḷaiyāṭal kāṇīrō "
    "piḷḷai illāda vandiyiṉ kūliyāḷāy piṭṭukku maṇ cumakkavē vandu "
    "pittaraippōlē kaip pirambālē paṭṭa aṭi udaṉē ellārmutukilum uṇarndha aṭi"
)

with col_inp:
    user_passage = st.text_area(
        "Input Tamil Verse (IAST Diacritics or Plain ASCII like 'aadal Kanero'):",
        value=default_passage,
        height=115
    )

results = parse_passage(user_passage)

full_en = (
    "Will you not witness the cosmic dance, the playful sport, the sacred divine leela — "
    "coming as a hired laborer for childless Vandhi just to carry earth in exchange for pittu (sweet rice cake), "
    "receiving a blow from a handheld cane like a madman, a blow that was instantaneously felt upon everyone's back!"
)

df_verse = pd.DataFrame([
    {"LANGUAGE": "Tamil (தமிழ்)", "SCRIPT": " ".join(r["ta"] for r in results), "TRANSLITERATION": " ".join(r["t_ta"] for r in results)},
    {"LANGUAGE": "Telugu (తెలుగు)", "SCRIPT": " ".join(r["te"] for r in results), "TRANSLITERATION": " ".join(r["t_te"] for r in results)},
    {"LANGUAGE": "Malayalam (മലയാളം)", "SCRIPT": " ".join(r["ma"] for r in results), "TRANSLITERATION": " ".join(r["t_ma"] for r in results)},
    {"LANGUAGE": "Kannada (ಕನ್ನಡ)", "SCRIPT": " ".join(r["ka"] for r in results), "TRANSLITERATION": " ".join(r["t_ka"] for r in results)},
    {"LANGUAGE": "English Translation", "SCRIPT": full_en, "TRANSLITERATION": "Aadal Kanero - Pittukku Mann Sumanthathu - Thiruvilaiyadal Puranam"}
])

df_a = pd.DataFrame([{"ROMAN INPUT": r["roman_surface"], "ENGLISH": r["translation"], "TAMIL": r["ta"], "TELUGU": r["te"], "MALAYALAM": r["ma"], "KANNADA": r["ka"]} for r in results])
df_b = pd.DataFrame([{"ROMAN SURFACE": r["roman_surface"], "ROOT": r["root"], "TAMIL MORPHOLOGY": r["breakdown_native"]} for r in results])
df_c = pd.DataFrame([{"ROMAN SURFACE": r["roman_surface"], "ROOT": r["root"], "ROMAN MORPHOLOGY": r["breakdown_roman"]} for r in results])
df_d = pd.DataFrame([{"ROMAN INPUT": r["roman_surface"], "TAMIL TRANSLIT": r["t_ta"], "TELUGU TRANSLIT": r["t_te"], "MALAYALAM TRANSLIT": r["t_ma"], "KANNADA TRANSLIT": r["t_ka"]} for r in results])

st.markdown('<div class="section-hdr">📜 Full Verse Presentation (All Languages &amp; English Translation)</div>', unsafe_allow_html=True)
for _, row in df_verse.iterrows():
    if "English" in row["LANGUAGE"]:
        st.success(f"**{row['LANGUAGE']}:** {row['SCRIPT']}")
    else:
        st.info(f"**{row['LANGUAGE']}:** {row['SCRIPT']}  \n*{row['TRANSLITERATION']}*")

st.markdown('<div class="section-hdr">🔍 Tolkappiyam Slot-Matrix &amp; Lexical Tables</div>', unsafe_allow_html=True)

if pdf_print_mode:
    st.markdown("**Table A — Multi-Dravidian Machine Translation**")
    st.table(df_a)
    st.markdown("**Table B — Native Tamil Morphological Breakdown**")
    st.table(df_b)
    st.markdown("**Table C — Romanized Morphological Breakdown**")
    st.table(df_c)
    st.markdown("**Table D — Parallel Target Transliteration**")
    st.table(df_d)
else:
    t1, t2, t3, t4 = st.tabs(["Table A: Machine Translation", "Table B: Native Tamil Morphology", "Table C: Romanized Morphology", "Table D: Target Transliteration"])
    with t1: st.dataframe(df_a, use_container_width=True, hide_index=True, height=760)
    with t2: st.dataframe(df_b, use_container_width=True, hide_index=True, height=760)
    with t3: st.dataframe(df_c, use_container_width=True, hide_index=True, height=760)
    with t4: st.dataframe(df_d, use_container_width=True, hide_index=True, height=760)

sheets_map = {"Full Verse - All Languages": df_verse, "Table A - Machine Translation": df_a, "Table B - Native Morphology": df_b, "Table C - Roman Morphology": df_c, "Table D - Target Translit": df_d}

# Self-contained HTML report with embedded Base64 image for reliable printing & PDF saving
print_html = f"""<!DOCTYPE html><html><head><meta charset="UTF-8"><title>{PIPELINE_TITLE}</title>
<style>
  @page {{ size: A4 landscape; margin: 12mm; }}
  body {{ font-family: 'Nirmala UI', 'Segoe UI', sans-serif; color: #1e293b; font-size: 10pt; }}
  h1 {{ font-size: 14pt; color: #0f172a; border-bottom: 2px solid #2563eb; padding-bottom: 4px; }}
  h2 {{ font-size: 11.5pt; color: #1e3a8a; margin-top: 16px; page-break-after: avoid; }}
  .hero-img {{ margin: 10px 0 14px 0; text-align: left; page-break-inside: avoid; }}
  .hero-img img {{ max-width: {img_width}px; height: auto; border-radius: 6px; border: 1px solid #cbd5e1; }}
  .img-cap {{ font-size: 8.5pt; color: #475569; margin-top: 4px; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 6px; page-break-inside: auto; }}
  tr {{ page-break-inside: avoid; page-break-after: auto; }}
  th {{ background: #1e3a8a; color: #fff; text-align: left; padding: 6px 8px; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  td {{ padding: 5px 8px; border: 1px solid #cbd5e1; }}
  tr:nth-child(even) {{ background: #f8fafc; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
</style></head><body>
<h1>{PIPELINE_TITLE}</h1>
<p><strong>Generated:</strong> {PIPELINE_TIMESTAMP}</p>
<div class="hero-img">
  <img src="{img_data_uri}" alt="{img_caption}" />
  <div class="img-cap">{img_caption}</div>
</div>
<h2>Full Verse Presentation</h2>{df_verse.to_html(index=False, border=0)}
<h2>Table A — Machine Translation</h2>{df_a.to_html(index=False, border=0)}
<h2>Table B — Native Tamil Morphology</h2>{df_b.to_html(index=False, border=0)}
<h2>Table C — Romanized Morphology</h2>{df_c.to_html(index=False, border=0)}
<h2>Table D — Target Transliteration</h2>{df_d.to_html(index=False, border=0)}
</body></html>"""

c1, c2, c3 = st.columns(3)
if HAS_OPENPYXL:
    excel_bytes = build_excel_bytes(sheets_map)
    with c1:
        st.download_button(
            "📥 Download Excel (.xlsx)",
            data=excel_bytes,
            file_name="aadal_kanero_morphology_matrix.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
else:
    csv_bytes = df_a.to_csv(index=False).encode("utf-8-sig")
    with c1:
        st.download_button(
            "📥 Download CSV (.csv)",
            data=csv_bytes,
            file_name="aadal_kanero_morphology.csv",
            mime="text/csv",
            use_container_width=True
        )

with c2:
    st.download_button(
        "🖨️ Download Print-Ready HTML (For PDF)",
        data=print_html.encode("utf-8"),
        file_name="aadal_kanero_print_report.html",
        mime="text/html",
        use_container_width=True
    )

if save_local:
    os.makedirs(local_dir, exist_ok=True)
    local_html = os.path.join(local_dir, "aadal_kanero_print_report.html")
    with open(local_html, "w", encoding="utf-8") as hf:
        hf.write(print_html)
    if HAS_OPENPYXL:
        local_xlsx = os.path.join(local_dir, "aadal_kanero_morphology_matrix.xlsx")
        with open(local_xlsx, "wb") as f:
            f.write(excel_bytes)
    with c3:
        st.success(f"Saved reports to:\n`{local_dir}`")
