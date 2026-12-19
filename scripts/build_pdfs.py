"""Build 4 technical PDFs (French) for the ANC jury into docs/pdf/.

Engine order: pandoc + Chromium headless -> reportlab fallback.
Set HUBI_CHROME=/path/to/chrome to choose the browser binary.
"""
from __future__ import annotations

import glob
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "pdf"
MAX_BYTES = 10 * 1024 * 1024

DOCS = {
    "01_Hubi_dossier_technique.pdf": ("Hubi — Dossier technique", ["README.md", "docs/architecture.md"]),
    "02_Hubi_menaces_radar_confidentialite.pdf": ("Hubi — Modèle de menace, radar national et confidentialité",
                                                   ["docs/threat_model.md", "docs/privacy.md"]),
    "03_Hubi_evaluation_et_limites.pdf": ("Hubi — Évaluation (données SYNTHÉTIQUES) et limites",
                                          ["docs/results.md", "docs/limits.md", "docs/native_review.md"]),
    "04_Hubi_demonstration_et_decisions.pdf": ("Hubi — Démonstration, installation et décisions",
                                               ["docs/demo_script.md", "RAPPORT_FINAL.md", "DECISIONS.md", "STATUS.md"]),
}

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body { font-family: 'DejaVu Sans', 'Noto Sans', 'Noto Naskh Arabic', Arial, sans-serif; font-size: 10.5pt;
       line-height: 1.45; color: #1d2733; }
h1 { color: #0b4f8a; font-size: 19pt; border-bottom: 3px solid #0b4f8a; padding-bottom: 4px; page-break-before: always; }
h1:first-of-type { page-break-before: avoid; }
h2 { color: #0b4f8a; font-size: 14pt; margin-top: 18px; }
h3 { font-size: 12pt; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; font-size: 9pt; page-break-inside: auto; }
th, td { border: 1px solid #b8c4d0; padding: 4px 6px; vertical-align: top; }
th { background: #e8f0f8; }
tr { page-break-inside: avoid; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.6pt; background: #f2f4f7; padding: 0 2px; }
pre { background: #f2f4f7; padding: 8px; font-size: 8.2pt; white-space: pre-wrap; border-left: 3px solid #0b4f8a; }
blockquote { border-left: 4px solid #e0a000; background: #fff8e1; margin: 8px 0; padding: 6px 10px; }
.cover { text-align: center; margin-top: 70mm; page-break-after: always; }
.cover h1 { border: none; font-size: 28pt; page-break-before: avoid; }
.cover p { font-size: 12pt; color: #44515e; }
.synth { color: #a00; font-weight: bold; }
"""


def find_chrome() -> str | None:
    cands = [os.environ.get("HUBI_CHROME", "")]
    cands += sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux64/chrome"), reverse=True)
    cands += [shutil.which(n) or "" for n in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable")]
    cands += ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    return next((c for c in cands if c and Path(c).exists()), None)


def rewrite_links(md: str) -> str:
    # links to repository files are meaningless in a PDF: keep the text, show the path
    return re.sub(r"\[([^\]]+)\]\((?!https?://)([^)]+)\)", r"\1 (`\2`)", md)


def combined_markdown(files: list[str]) -> str:
    parts = []
    for f in files:
        text = (ROOT / f).read_text(encoding="utf-8")
        if not text.lstrip().startswith("# "):
            text = f"# {Path(f).stem}\n\n" + text
        parts.append(rewrite_links(text))
    return "\n\n".join(parts)


def cover(title: str) -> str:
    return (f'<div class="cover"><h1>{html.escape(title)}</h1>'
            "<p>Concours national d'innovation en cybersécurité — ANC, Djibouti</p>"
            f"<p>Prototype Hubi · {date.today().strftime('%d/%m/%Y')}</p>"
            '<p class="synth">Résultats obtenus sur données SYNTHÉTIQUES — pas de performance réelle.</p>'
            "<p>Dépôt : https://github.com/abomed95/Hubi</p></div>")


def build_with_chrome(name: str, title: str, files: list[str], chrome: str) -> Path:
    with tempfile.TemporaryDirectory() as tmp:
        md = Path(tmp) / "doc.md"
        md.write_text(combined_markdown(files), encoding="utf-8")
        body = subprocess.run(["pandoc", str(md), "-f", "gfm", "-t", "html5"], check=True,
                              capture_output=True, text=True).stdout
        page = (f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>{html.escape(title)}</title>'
                f"<style>{CSS}</style></head><body>{cover(title)}{body}</body></html>")
        page_path = Path(tmp) / "doc.html"
        page_path.write_text(page, encoding="utf-8")
        out = OUT / name
        subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", page_path.as_uri()], check=True, capture_output=True, timeout=120)
        return out


def build_with_reportlab(name: str, title: str, files: list[str]) -> Path:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer

    styles = getSampleStyleSheet()
    story = [Spacer(1, 200), Paragraph(html.escape(title), styles["Title"]),
             Paragraph("Résultats sur données SYNTHÉTIQUES", styles["Normal"]), PageBreak()]
    for line in combined_markdown(files).splitlines():
        s = html.escape(line)
        if line.startswith("# "):
            story.append(Paragraph(s[2:], styles["Heading1"]))
        elif line.startswith("## "):
            story.append(Paragraph(s[3:], styles["Heading2"]))
        elif line.startswith("|") or line.startswith("    ") or line.startswith("```"):
            story.append(Preformatted(line[:150], styles["Code"]))
        elif line.strip():
            story.append(Paragraph(s, styles["Normal"]))
    out = OUT / name
    SimpleDocTemplate(str(out), pagesize=A4, title=title).build(story)
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    chrome = find_chrome()
    use_chrome = chrome is not None and shutil.which("pandoc") is not None
    print(f"Moteur : {'pandoc + ' + chrome if use_chrome else 'reportlab (repli)'}")
    ok = True
    for name, (title, files) in DOCS.items():
        try:
            out = build_with_chrome(name, title, files, chrome) if use_chrome else build_with_reportlab(name, title, files)
        except Exception as exc:  # fall back per document
            print(f"  {name} : échec du moteur principal ({exc}), repli reportlab")
            out = build_with_reportlab(name, title, files)
        size = out.stat().st_size
        ok &= size < MAX_BYTES
        print(f"  {out.relative_to(ROOT)} : {size / 1024:.0f} Ko {'OK' if size < MAX_BYTES else 'TROP GROS'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
