# Aadal-Kaanero-Thiruvizhadal
Verse from Thiruvizzhaiyadal Aadal Kaneero , an episode known as Pitukku Mann Sumantha Padalam eanacted by lord Siva
# 🏛️ Āḍal Kāṇīro — Tiruvilaiyadal Classical Verse Parser & Pan-Dravidian MT

An interactive **Computational Dravidian Philology & Classical Verse Synthesis** web application built with **Streamlit**. Grounded in the classical morphosyntactic slot principles of the ***Tolkāppiyam*** (*Peyarsol*, *Urisol*, *Iṭaiccol*, and *Vinaiysol*), the engine parses classical Tamil verse (*"āḍal kāṇīro vilaiyāḍal kāṇīro..."* from the *Tiruvilaiyāṭal Purāṇam* — *Piṭṭukku Maṇ Sumanta Paṭalam*) and renders parallel multi-script translations across **Tamil**, **Telugu**, **Kannada**, and **Malayalam**, accompanied by **ISO 15919 Romanization** and a **punctuated English structural gloss**.

🔗 **Live Web Application:** [Launch Āḍal Kāṇīro Classical Verse Parser](https://streamlit.app)

---

## ✨ Key Features

- **Dual-Script Classical Input:** Accepts either **Tamil Unicode** or **ISO 15919 Romanized** verse input with one-click preset loaders.
- ***Tolkāppiyam* Morphosyntactic Slot Decomposition:** Segments classical agglutinative tokens into root lexemes, case suffixes (*Vēṟṟumai*), participial markers, and finite interrogative/past-tense inflections.
- **Parallel Pan-Dravidian Synthesis:** Generates aligned output cards in **Tamil (`TA`)**, **Telugu (`TE`)**, **Kannada (`KN`)**, and **Malayalam (`ML`)** using crisp Google `Noto Sans` Indic typography.
- **Punctuated English Literary Gloss:** Renders a unified, dark-olive semantic translation highlighting cultural context (*Thiruvizhaiyadal*, *Leela*, *Vandhi*, *pittu*).
- **4-Sheet Excel Morphology Matrix Export (`.xlsx`):** Download a formatted multi-sheet workbook containing token-by-token morphological glosses and full comparative translations.

---

## 📂 Repository Structure

```text
Aadal-Kaanero-Thiruvizhadal/
├── aadal_kanero_app.py              # Primary Streamlit web application
├── app.py                           # Synchronized entry-point alias
├── requirements.txt                 # Python dependencies (streamlit, pandas, openpyxl, Pillow)
├── README.md                        # Project documentation
└── assets/
    └── tiruvilaiyadal_banner.png    # Default classical heritage illustration rendered at startup
```

---

## 🚀 Run Locally

```bash
git clone https://github.com<your-username>/Aadal-Kaanero-Thiruvizhadal.git
cd Aadal-Kaanero-Thiruvizhadal
pip install -r requirements.txt
streamlit run aadal_kanero_app.py
```
