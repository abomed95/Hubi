#!/usr/bin/env bash
# Génère les documents techniques PDF de Hubi dans docs/pdf/ (< 10 Mo chacun).
# Moteur : pandoc (Markdown -> HTML) + Chromium/Chrome headless (HTML -> PDF).
# Repli automatique : reportlab (PDF simple) si pandoc ou Chromium sont absents.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/build_pdfs.py "$@"
