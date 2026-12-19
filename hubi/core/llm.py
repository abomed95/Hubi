"""OPTIONAL LLM layer: rephrase Hubi's explanation in a friendlier tone.

* Disabled unless HUBI_LLM=1 AND the ``anthropic`` package and credentials
  (ANTHROPIC_API_KEY) are available. Hubi works fully without it.
* Privacy: only Hubi's own template explanation is sent, never the user's
  message (which may hold personal data).
* Guard rails: if the rephrased text claims the message is "safe", drops the
  risk label, errors out, times out or is refused, the template text is kept.
"""
from __future__ import annotations

import logging
import os

from .explain import LEVEL_LABEL, contains_safe_claim

log = logging.getLogger(__name__)

LANG_NAMES = {"fr": "French", "so": "Somali", "ar": "Arabic", "en": "English"}
DEFAULT_MODEL = "claude-opus-5-5"

SYSTEM = (
    "You rewrite the answer of Hubi, an anti-scam assistant for people in Djibouti. "
    "Rewrite the text below in {language}, in plain words for a non-technical reader, "
    "at most 8 short lines. Keep the first line (the risk label with its emoji) exactly as it is. "
    "Keep every reason and the recommended action; do not add new facts. "
    "Never say or imply the message is safe, secure or risk-free: at best say that no scam "
    "signal was detected and the reader should stay careful. Output only the rewritten text."
)


def enabled() -> bool:
    if os.environ.get("HUBI_LLM", "0") != "1":
        return False
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"))


def rephrase(text: str, lang: str, level: str) -> tuple[str, bool]:
    """Return (text, used_llm). Never raises."""
    if not enabled():
        return text, False
    try:
        import anthropic

        client = anthropic.Anthropic(timeout=15.0, max_retries=1)
        response = client.beta.messages.create(
            model=os.environ.get("HUBI_LLM_MODEL", DEFAULT_MODEL),
            max_tokens=1024,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": "low"},
            system=SYSTEM.format(language=LANG_NAMES.get(lang, "French")),
            messages=[{"role": "user", "content": text}],
        )
        if response.stop_reason == "refusal":
            return text, False
        out = "".join(b.text for b in response.content if getattr(b, "type", "") == "text").strip()
        label = LEVEL_LABEL[level][lang]
        if not out or label not in out or contains_safe_claim(out, lang):
            log.info("reformulation LLM rejetée par les garde-fous")
            return text, False
        return out, True
    except Exception as exc:  # network, auth, SDK version... -> template text
        log.warning("couche LLM indisponible : %s", exc)
        return text, False
