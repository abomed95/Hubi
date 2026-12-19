"""Voice note -> text (OPTIONAL).

Uses faster-whisper ONLY if it is installed AND a model is already available
locally (``HUBI_WHISPER_MODEL`` = local directory path). Hubi never downloads
a model at start-up. Speech recognition is weak for Somali: the result is
flagged as low-confidence and the transcript is always shown back to the user.
Never raises: returns ``ok=False`` with a reason code instead.
"""
from __future__ import annotations

import logging
import os
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

log = logging.getLogger(__name__)

_MODEL = None


@dataclass
class AsrResult:
    ok: bool
    text: str = ""
    lang: str | None = None
    confidence: float = 0.0
    error: str | None = None  # asr_unavailable / asr_failed


def model_path() -> str | None:
    p = os.environ.get("HUBI_WHISPER_MODEL", "").strip()
    return p if p and Path(p).exists() else None


def available() -> bool:
    if model_path() is None or shutil.which("ffmpeg") is None:
        return False
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        return False
    return True


def _model():
    global _MODEL
    if _MODEL is None:
        from faster_whisper import WhisperModel

        _MODEL = WhisperModel(model_path(), device="cpu", compute_type="int8")
    return _MODEL


def audio_to_text(data: bytes, suffix: str = ".ogg") -> AsrResult:
    if not available():
        return AsrResult(ok=False, error="asr_unavailable")
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
            f.write(data)
            tmp = f.name
        segments, info = _model().transcribe(tmp, vad_filter=True, beam_size=1)
        text = " ".join(s.text.strip() for s in segments).strip()
        lang = {"so": "so", "ar": "ar", "fr": "fr", "en": "en"}.get(getattr(info, "language", ""), None)
        conf = float(getattr(info, "language_probability", 0.0) or 0.0)
        if len(text) < 4:
            return AsrResult(ok=False, error="asr_failed", lang=lang)
        if lang == "so":  # known weak spot: be explicit
            conf = min(conf, 0.5)
        return AsrResult(ok=True, text=text, lang=lang, confidence=conf)
    except Exception as exc:
        log.warning("reconnaissance vocale en échec : %s", exc)
        return AsrResult(ok=False, error="asr_failed")
    finally:
        if tmp:
            try:
                os.unlink(tmp)
            except OSError:
                pass
