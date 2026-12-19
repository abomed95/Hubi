"""Lightweight, offline language identification for fr / ar / so / en.

Three signals are combined:
1. script: share of Arabic letters vs Latin letters;
2. keyword hits (function words, see ``lexicon.LANG_KEYWORDS``);
3. character trigram profiles built from small seed texts below.

Arabic written in Latin letters ("arabizi") is reported as ``ar`` with
``script="latin"`` so that Hubi answers in Arabic script.
Somali seed text: needs_native_review.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field

from .lexicon import LANG_KEYWORDS

SUPPORTED = ("fr", "so", "ar", "en")
DEFAULT_LANG = "fr"

SEED = {
    "fr": (
        "bonjour votre compte a ete credite merci de votre confiance nous vous informons que "
        "le paiement est disponible veuillez vous presenter au guichet avec votre piece d'identite "
        "je suis a la maison ce soir est-ce que tu peux passer demain matin pour le dejeuner "
        "les enfants vont bien et la famille te salue rendez-vous a la mosquee apres la priere"
    ),
    "so": (
        "waxaad heshay lacag fadlan ha la wadaagin koodhka qofna akoonkaaga waa la cusbooneysiiyay "
        "hooyo waan imanayaa caawa iyo carruurta waa nabad mahadsanid walaal sidee tahay berri "
        "subax ayaan kuu imaan doonaa shaqada waxay bilaabaneysaa saacad sideed magaalada jabuuti "
        "waxaan ku sugayaa suuqa galabta ee maanta lacagta waxaa laguu soo diray"
    ),
    "en": (
        "hello your account has been credited thank you for your trust we inform you that the "
        "payment is available please come to the office with your identity card i am at home "
        "tonight can you come tomorrow morning for lunch the kids are fine and the family says hi"
    ),
    "ar_latn": (
        "salam habibi kifak inta wein ana fi el bait wallah ma 3ndi flous bukra inshallah "
        "nshoufak ya akhi shukran ktir mabrouk 3alek ersel li el ra9m ba3d el salat"
    ),
}

ARABIC_LETTER = re.compile(r"[\u0600-\u06ff\u0750-\u077f]")
LATIN_LETTER = re.compile(r"[a-zA-Z\u00c0-\u024f]")
WORD = re.compile(r"[\w'\-]+", re.UNICODE)
ARABIZI_DIGIT_WORD = re.compile(r"\b[a-z]*[a-z][2379][a-z]+\b|\b[2379][a-z]{2,}\b")


def _trigrams(text: str) -> Counter:
    text = f" {re.sub(r'[^a-z ]', ' ', text.lower())} "
    text = re.sub(r" +", " ", text)
    return Counter(text[i : i + 3] for i in range(len(text) - 2))


_PROFILES = {lang: _trigrams(txt) for lang, txt in SEED.items()}


def _cosine(a: Counter, b: Counter) -> float:
    common = set(a) & set(b)
    num = sum(a[k] * b[k] for k in common)
    den = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return num / den if den else 0.0


@dataclass
class LangResult:
    lang: str                       # reply language: fr / so / ar / en
    confidence: float
    script: str                     # arabic / latin / mixed / none
    arabizi: bool = False
    scores: dict = field(default_factory=dict)
    code_switching: bool = False    # several languages detected in the same message


def identify(text: str, hint: str | None = None) -> LangResult:
    text = text or ""
    n_ar = len(ARABIC_LETTER.findall(text))
    n_lat = len(LATIN_LETTER.findall(text))
    total = n_ar + n_lat
    if total == 0:
        lang = hint if hint in SUPPORTED else DEFAULT_LANG
        return LangResult(lang=lang, confidence=0.0, script="none")

    script = "arabic" if n_ar / total > 0.6 else "latin" if n_lat / total > 0.6 else "mixed"
    lower = text.lower()
    words = WORD.findall(lower)

    kw = {lang: 0.0 for lang in LANG_KEYWORDS}
    for lang, vocab in LANG_KEYWORDS.items():
        for w in words:
            if w in vocab:
                kw[lang] += 1.0
        for phrase in (v for v in vocab if " " in v):
            if phrase in lower:
                kw[lang] += 1.0
    kw["ar_latn"] += 1.5 * len(ARABIZI_DIGIT_WORD.findall(lower))
    kw["ar"] = n_ar / max(1, total) * max(3.0, len(words))

    tri = _trigrams(lower)
    ngram = {lang: _cosine(tri, prof) for lang, prof in _PROFILES.items()}

    scores = {}
    norm = max(1, len(words))
    for lang in ("fr", "so", "en", "ar_latn"):
        scores[lang] = kw[lang] / norm * 3.0 + ngram.get(lang, 0.0)
    scores["ar"] = kw["ar"] / norm * 3.0
    if script == "arabic":
        scores["ar"] += 2.0

    best = max(scores, key=scores.get)
    ranked = sorted(scores.values(), reverse=True)
    margin = ranked[0] - ranked[1] if len(ranked) > 1 else ranked[0]
    confidence = max(0.0, min(1.0, margin / (ranked[0] + 1e-9)))
    strong = [l for l, v in kw.items() if v >= 2 and l != "ar"] + (["ar"] if n_ar >= 3 else [])
    code_switching = len(set(s.replace("ar_latn", "ar") for s in strong)) > 1

    arabizi = best == "ar_latn"
    lang = "ar" if arabizi else best
    if confidence < 0.05 and hint in SUPPORTED:
        lang = hint
    return LangResult(lang=lang, confidence=round(confidence, 3), script=script, arabizi=arabizi,
                      scores={k: round(v, 3) for k, v in scores.items()}, code_switching=code_switching)
