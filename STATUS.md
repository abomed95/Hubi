# Statut d'avancement

| Palier | Date | État | Détail |
|---|---|---|---|
| P0 | 2026-12-19 | ✅ | Pipeline texte (normalisation, langue fr/so/ar/en + arabizi, traits, classifieur hybride calibré, explications 4 langues), corpus SYNTHÉTIQUE 2 474 messages + 30 adversariaux, évaluation par gabarit, simulateur de chat Streamlit, CLI. `pytest` : 37 tests verts. |
| P1 | 2026-12-19 | ✅ | Radar SQLite anonymisé (agrégats ≥ 3, export CSV, tendances), tableau de bord Streamlit avec données de démo SYNTHÉTIQUES (vérifié dans Chromium), anonymisation (`privacy.py`), bot Telegram (testé hors ligne : construction, langues, enregistrement radar). `pytest` : 44 tests verts. |
| P2 | 2026-12-19 | ✅ partiel | OCR réel vérifié (tesseract 5.3.4 + fra/ara/eng ; **pas de paquet somali** via apt, le somali passe par le modèle latin) sur des captures fictives `docs/demo_assets/`. Reconnaissance vocale : code faster-whisper prêt mais **non testé avec un vrai modèle** (aucun téléchargement autorisé au lancement) ; dégradation propre testée (message multilingue). Squelette WhatsApp FastAPI testé avec un client de test (handshake, signature HMAC, réponses), **non testé avec Meta**. `pytest` : 45 tests verts. |
| P3 | 2026-12-19 | ✅ | README (installation en 3 commandes), docs/architecture, threat_model, privacy, results, limits, native_review, demo_script (4 min 45 s) ; `scripts/build_pdfs.sh` → 4 PDF (128-221 Ko) ; vérification sur un clone neuf : `pytest` 45 verts, `make demo` démarre hors ligne. |
