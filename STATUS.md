# Statut d'avancement

| Palier | Date | État | Détail |
|---|---|---|---|
| P0 | 2026-12-19 | ✅ | Pipeline texte (normalisation, langue fr/so/ar/en + arabizi, traits, classifieur hybride calibré, explications 4 langues), corpus SYNTHÉTIQUE 2 474 messages + 30 adversariaux, évaluation par gabarit, simulateur de chat Streamlit, CLI. `pytest` : 37 tests verts. |
| P1 | 2026-12-19 | ✅ | Radar SQLite anonymisé (agrégats ≥ 3, export CSV, tendances), tableau de bord Streamlit avec données de démo SYNTHÉTIQUES (vérifié dans Chromium), anonymisation (`privacy.py`), bot Telegram (testé hors ligne : construction, langues, enregistrement radar). `pytest` : 44 tests verts. |
