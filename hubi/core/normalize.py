"""Text normalisation.

Produces three views of a message:
* ``clean``    : Unicode-normalised text with invisible characters removed and
                 obvious filter-evasion tricks undone (spaced letters, hxxp, [.]).
* ``skeleton`` : lower-case ``clean`` with Latin accents stripped, Arabic letters
                 unified and leetspeak inside words mapped back (cl1quez -> cliquez).
                 Used for keyword matching and by the classifier.
* ``obfuscation`` : list of evasion tricks that were detected (itself a signal).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

ZERO_WIDTH = re.compile("[\u200b\u200c\u200d\u200e\u200f\u2060\u2061\u2062\u2063\ufeff\u00ad]")
ARABIC_DIACRITICS = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
TATWEEL = "\u0640"
# Separators sometimes inserted between letters to dodge filters.
SPACED_PUNCT = re.compile(r"(?<![\w])((?:[^\W\d_][.\-_*·•|/]){2,}[^\W\d_])(?![\w])")
SPACED_BLANK = re.compile(r"(?<![\w])((?:[^\W\d_] ){3,}[^\W\d_])(?![\w])")
DEFANG = [
    (re.compile(r"\bhxxps\b", re.I), "https"),
    (re.compile(r"\bhxxp\b", re.I), "http"),
    (re.compile(r"\[\s*\.\s*\]|\(\s*\.\s*\)|\{\s*\.\s*\}"), "."),
    (re.compile(r"\s*\(\s*dot\s*\)\s*|\s*\[\s*dot\s*\]\s*", re.I), "."),
]
LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"})
WORD_WITH_DIGITS = re.compile(r"\b(?=\w*[^\W\d_])(?=\w*[013457@$])[\w@$]+\b")
# Cyrillic / Greek letters that look like Latin ones (homoglyphs).
HOMOGLYPHS = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y", "і": "i",
    "ο": "o", "α": "a", "ε": "e", "ρ": "p", "κ": "k", "ν": "v",
})
ARABIC_UNIFY = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"})
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


@dataclass
class Normalized:
    original: str
    clean: str
    skeleton: str
    obfuscation: list[str] = field(default_factory=list)


def _strip_latin_accents(text: str) -> str:
    out = []
    for ch in unicodedata.normalize("NFD", text):
        if unicodedata.category(ch) == "Mn" and not ("\u0600" <= ch <= "\u06ff"):
            continue
        out.append(ch)
    return unicodedata.normalize("NFC", "".join(out))


def _leet_fix(word: str) -> str:
    # Pure numbers, codes like "24h" and amounts are left untouched.
    alpha = sum(c.isalpha() for c in word)
    digits = sum(c in "013457@$" for c in word)
    if alpha < 3 or digits > 2 or re.fullmatch(r"[^\W\d_]+\d+", word) or re.fullmatch(r"\d+[^\W\d_]+", word):
        return word
    return word.translate(LEET)


def normalize(text: str) -> Normalized:
    text = text or ""
    tricks: list[str] = []
    t = unicodedata.normalize("NFKC", text)
    if ZERO_WIDTH.search(t):
        tricks.append("invisible_chars")
        t = ZERO_WIDTH.sub("", t)
    homo = t.translate(HOMOGLYPHS)
    if homo != t:
        tricks.append("homoglyphs")
        t = homo
    for pattern, repl in DEFANG:
        if pattern.search(t):
            tricks.append("defanged_link")
            t = pattern.sub(repl, t)
    if SPACED_PUNCT.search(t) or SPACED_BLANK.search(t):
        tricks.append("spaced_letters")
        t = SPACED_PUNCT.sub(lambda m: re.sub(r"[.\-_*·•|/]", "", m.group(1)), t)
        t = SPACED_BLANK.sub(lambda m: m.group(1).replace(" ", ""), t)
    t = t.replace(TATWEEL, "")
    t = ARABIC_DIACRITICS.sub("", t)
    t = t.translate(ARABIC_DIGITS)
    t = re.sub(r"[ \t]+", " ", t).strip()
    clean = t

    sk = _strip_latin_accents(clean.lower()).translate(ARABIC_UNIFY)
    sk = sk.replace("’", "'").replace("`", "'")
    leet_hits = [w for w in WORD_WITH_DIGITS.findall(sk) if _leet_fix(w) != w]
    # Arabizi digits (3, 7, 2, 9) are a writing system, not an evasion trick.
    if any(not re.search(r"[2379]", w) for w in leet_hits):
        tricks.append("leetspeak")
    sk_leet = WORD_WITH_DIGITS.sub(lambda m: _leet_fix(m.group(0)), sk)
    # keep both: original-digit words help arabizi detection, leet-fixed help keywords
    skeleton = sk_leet
    return Normalized(original=text, clean=clean, skeleton=skeleton, obfuscation=sorted(set(tricks)))
