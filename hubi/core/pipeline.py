"""Hubi pipeline: normalisation -> language -> features -> classification -> explanation.

Entry points (all return a :class:`HubiResult`, none of them raises on bad input):
* :func:`analyze_text`  - SMS, message or link
* :func:`analyze_image` - screenshot (OCR optional)
* :func:`analyze_voice` - voice note (speech recognition optional)
"""
from __future__ import annotations

import logging
from dataclasses import asdict, dataclass, field

from . import explain, llm
from .classifier import Engine
from .language_id import identify

log = logging.getLogger(__name__)


@dataclass
class HubiResult:
    ok: bool
    lang: str
    reply: str                              # text shown to the user
    level: str | None = None                # high / medium / low
    risk: float | None = None
    category: str | None = None
    reasons: list[str] = field(default_factory=list)
    features: list[str] = field(default_factory=list)
    evidence: dict = field(default_factory=dict)
    suspicious_domain: str | None = None
    rule_score: float | None = None
    p_scam_ml: float | None = None
    mode: str | None = None
    input_type: str = "text"
    transcript: str | None = None
    error: str | None = None
    llm_used: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


def _record(res: HubiResult, channel: str, text: str) -> None:
    try:
        from ..radar.store import record_event

        record_event(category=res.category or "legit", lang=res.lang, channel=channel,
                     level=res.level or "low", score=res.risk or 0.0,
                     domain=res.suspicious_domain, text=text)
    except Exception as exc:  # the radar must never break the user answer
        log.warning("radar indisponible : %s", exc)


def analyze_text(text: str, channel: str = "cli", lang_hint: str | None = None, record: bool = False,
                 input_type: str = "text", transcript: str | None = None, use_llm: bool = True) -> HubiResult:
    text = (text or "").strip()
    if not text:
        lang = lang_hint if lang_hint in explain.LANGS else "fr"
        return HubiResult(ok=False, lang=lang, reply=explain.system_message("empty", lang),
                          input_type=input_type, error="empty")
    text = text[:4000]
    lang_res = identify(text, hint=lang_hint)
    lang = lang_res.lang
    pred, feats = Engine.get().predict(text)
    active = feats.active()
    reasons = explain.choose_reasons(pred.level, pred.category, active, feats.evidence,
                                     feats.suspicious_domain, ml_used=pred.p_scam_ml is not None
                                     and pred.p_scam_ml >= 0.5, lang=lang)
    reply = explain.render(pred.level, pred.category, reasons, lang, transcript=transcript)
    used = False
    if use_llm and llm.enabled():
        body = explain.render(pred.level, pred.category, reasons, lang)
        new_body, used = llm.rephrase(body, lang, pred.level)
        if used:
            reply = (explain.system_message("transcript", lang, text=transcript[:300]) + "\n\n" + new_body
                     if transcript else new_body)
    res = HubiResult(ok=True, lang=lang, reply=reply, level=pred.level, risk=pred.risk,
                     category=pred.category, reasons=reasons, features=active, evidence=feats.evidence,
                     suspicious_domain=feats.suspicious_domain, rule_score=pred.rule_score,
                     p_scam_ml=pred.p_scam_ml, mode=pred.mode, input_type=input_type,
                     transcript=transcript, llm_used=used)
    if record:
        _record(res, channel, text)
    return res


def analyze_image(data: bytes, channel: str = "cli", lang_hint: str | None = None, caption: str | None = None,
                  record: bool = False) -> HubiResult:
    from ..adapters.ocr import image_to_text

    ocr = image_to_text(data)
    text = " ".join(x for x in [caption or "", ocr.text] if x).strip()
    if not ocr.ok and not caption:
        lang = lang_hint if lang_hint in explain.LANGS else None
        reply = explain.system_message(ocr.error, lang) if lang else explain.multilingual(ocr.error)
        return HubiResult(ok=False, lang=lang or "fr", reply=reply, input_type="image", error=ocr.error)
    return analyze_text(text, channel=channel, lang_hint=lang_hint, record=record, input_type="image",
                        transcript=ocr.text or None)


def analyze_voice(data: bytes, channel: str = "cli", lang_hint: str | None = None, suffix: str = ".ogg",
                  record: bool = False) -> HubiResult:
    from ..adapters.asr import audio_to_text

    asr = audio_to_text(data, suffix=suffix)
    if not asr.ok:
        lang = asr.lang or (lang_hint if lang_hint in explain.LANGS else None)
        reply = explain.system_message(asr.error, lang) if lang else explain.multilingual(asr.error)
        return HubiResult(ok=False, lang=lang or "fr", reply=reply, input_type="voice", error=asr.error)
    return analyze_text(asr.text, channel=channel, lang_hint=asr.lang or lang_hint, record=record,
                        input_type="voice", transcript=asr.text)
