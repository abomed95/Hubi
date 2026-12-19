"""Screenshot -> text (OPTIONAL).

Uses pytesseract + the tesseract binary with language packs som/ara/fra/eng
when they are installed. Otherwise returns ``ok=False`` with a reason code so
that the caller can answer with a clear message in the user's language.
Never raises.
"""
from __future__ import annotations

import io
import logging
import shutil
from dataclasses import dataclass

log = logging.getLogger(__name__)

WANTED_LANGS = ["som", "ara", "fra", "eng"]


@dataclass
class OcrResult:
    ok: bool
    text: str = ""
    error: str | None = None  # ocr_unavailable / ocr_empty / ocr_error


def available() -> bool:
    if shutil.which("tesseract") is None:
        return False
    try:
        import pytesseract  # noqa: F401
        from PIL import Image  # noqa: F401
    except ImportError:
        return False
    return True


def _langs() -> str:
    import pytesseract

    try:
        installed = set(pytesseract.get_languages(config=""))
    except Exception:
        installed = {"eng"}
    chosen = [l for l in WANTED_LANGS if l in installed] or ["eng"]
    return "+".join(chosen)


def image_to_text(data: bytes) -> OcrResult:
    if not available():
        return OcrResult(ok=False, error="ocr_unavailable")
    try:
        import pytesseract
        from PIL import Image, ImageOps

        img = Image.open(io.BytesIO(data))
        img = ImageOps.grayscale(img)
        if img.width < 1000:  # small screenshots: upscale helps tesseract
            img = img.resize((img.width * 2, img.height * 2))
        text = pytesseract.image_to_string(img, lang=_langs())
        text = " ".join(text.split())
        if len(text) < 4:
            return OcrResult(ok=False, error="ocr_empty")
        return OcrResult(ok=True, text=text)
    except Exception as exc:
        log.warning("OCR en échec : %s", exc)
        return OcrResult(ok=False, error="ocr_empty")
