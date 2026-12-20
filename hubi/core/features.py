"""Hand-crafted scam features with evidence.

Every feature is binary (0/1) so it can be both explained to the user and
appended to the classifier input. ``RULE_WEIGHTS`` turn them into an
interpretable rule score in [0, 1].
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from urllib.parse import urlsplit

from . import lexicon as L
from .normalize import ARABIC_UNIFY, Normalized

URL_RE = re.compile(
    r"(?:(?:https?://|www\.)[^\s<>\"']+)|(?:\b[a-z0-9][a-z0-9\-]*(?:\.[a-z0-9\-]+)*\.[a-z]{2,10}(?:/[^\s<>\"']*)?)",
    re.I,
)
EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
PHONE_DJ_RE = re.compile(r"(?:\+|00)\s?253[\s.-]?(?:\d[\s.-]?){8}|\b77[\s.-]?\d{2}[\s.-]?\d{2}[\s.-]?\d{2}\b")
PHONE_INTL_RE = re.compile(r"(?:\+|00)\s?(?!253)\d{1,3}[\s.-]?(?:\d[\s.-]?){6,11}\d")
AMOUNT_RE = re.compile(
    r"\b\d[\d\s.,]{0,12}\s?(?:fdj|djf|francs?|\$|usd|dollars?|euros?|€|shilin|fdj\.)|"
    r"(?:\$|usd|€)\s?\d[\d\s.,]*|\d[\d\s.,]*\s?(?:فرنك|دولار|ريال)",
    re.I,
)
USSD_RE = re.compile(r"\*\d{2,4}(?:\*\d+)*#")
NOT_A_DOMAIN_TLDS = {"jpg", "png", "pdf", "doc", "docx", "txt", "mp3", "mp4", "ogg", "html", "php"}
COMMON_FALSE_DOMAINS = re.compile(r"^(?:\d+\.)+\d+$")  # decimals like 12.500


@dataclass
class UrlInfo:
    raw: str
    domain: str
    registered: str
    flags: list[str] = field(default_factory=list)


@dataclass
class Features:
    flags: dict[str, int]
    evidence: dict[str, list[str]]
    urls: list[UrlInfo]
    suspicious_domain: str | None

    def active(self) -> list[str]:
        return [k for k, v in self.flags.items() if v]


FEATURE_NAMES = [
    "has_url", "url_shortener", "suspicious_tld", "brand_lookalike", "ip_or_punycode_url",
    "insecure_http", "phone_number", "foreign_phone", "urgency", "credential_mention",
    "credential_request", "protective_notice", "prize", "advance_fee", "money_amount",
    "job_offer", "institution_mention", "institution_threat", "account_threat", "delivery",
    "charity", "mobile_money_error", "click_request", "obfuscation", "ussd_code", "email_address", "transaction_notice",
    "release_fee",
]

# Any of these signals means the message is NOT a plain transaction notice.
# Signals that stop a message from counting as a plain transaction notice. Urgency alone is NOT one:
# operators and users prefix genuine notices with "Urgent:" / "Degdeg:", and "hadda" ("now") appears in
# "current balance". Urgency only matters together with a request, which is checked separately.
TRANSACTION_BLOCKERS = [
    "has_url", "credential_request", "mobile_money_error", "advance_fee", "prize", "click_request",
    "account_threat", "institution_threat", "obfuscation", "job_offer", "charity", "delivery", "email_address",
]

RULE_WEIGHTS = {
    "credential_request": 0.55,
    "brand_lookalike": 0.45,
    "url_shortener": 0.30,
    "suspicious_tld": 0.25,
    "ip_or_punycode_url": 0.35,
    "insecure_http": 0.10,
    "foreign_phone": 0.20,
    "urgency": 0.15,
    "prize": 0.25,
    "advance_fee": 0.20,
    "institution_threat": 0.30,
    "account_threat": 0.20,
    "mobile_money_error": 0.25,
    "click_request": 0.15,
    "obfuscation": 0.30,
    "has_url": 0.10,
    "job_offer": 0.05,
    "delivery": 0.05,
    "charity": 0.05,
    "protective_notice": -0.45,
    "transaction_notice": -0.30,
    "release_fee": 0.35,
    "ussd_code": -0.10,
}


FUZZY_LANGS = {"so"}      # typo tolerance is only applied to Somali lexicon entries
FUZZY_MIN_LEN = 5         # shorter (compressed) words must match exactly
_TOKEN_RE = re.compile(r"[a-z0-9]+")
_REPEAT_RE = re.compile(r"(.)\1+")


def squeeze(word: str) -> str:
    """Collapse repeated letters (aa->a, dd->d): Somali long vowels and geminates
    are very often written single ("soo"/"so", "akoonkaaga"/"akonkaga")."""
    return _REPEAT_RE.sub(r"\1", word)


@lru_cache(maxsize=200_000)
def _fuzzy_word(token: str, word: str) -> bool:
    """``word`` is an already squeezed lexicon word."""
    t = squeeze(token)
    if t == word:
        return True
    if len(word) < FUZZY_MIN_LEN or abs(len(t) - len(word)) > 1 or t[:1] != word[:1]:
        return False  # typos rarely hit the first letter ("xaalad" is not "qalad")
    return _levenshtein(t, word) <= 1


@lru_cache(maxsize=20_000)
def _squeezed_phrase(phrase: str) -> tuple[str, ...]:
    return tuple(squeeze(w) for w in _TOKEN_RE.findall(phrase))


def _fuzzy_phrase(tokens: list[str], phrase: str) -> bool:
    words = _squeezed_phrase(phrase)
    n = len(words)
    if not n:
        return False
    for i in range(len(tokens) - n + 1):
        if all(_fuzzy_word(tokens[i + k], words[k]) for k in range(n)):
            return True
    return False


# French "dépôt de" is ambiguous: an advance-fee request ("faites un dépôt de garantie de 10 000 FDJ") or a
# receipt ("dépôt de 5 000 FDJ effectué"). It counts as a fee unless it reads as a receipt: a confirmation
# participle in the same sentence right after it, or "j'ai fait / nous avons effectué le dépôt" right before.
DEPOSIT_RECEIPT_RE = re.compile(
    r"\bdepot (?:de|d')[^.!?\n]{0,40}?\b(?:effectue|credite|enregistre|recu|reussi|confirme)e?s?\b"
    r"|\b(?:j'?ai|j ai|nous avons|on a) (?:fait|effectue) (?:le|un|mon|notre) depot\b"
)


def _match(skeleton: str, groups: dict[str, list[str]] | dict[str, set[str]]) -> list[str]:
    """Return the lexicon entries found in ``skeleton``.

    Latin entries match on word boundaries, Arabic entries as substrings. Somali
    entries are typo tolerant: letters are squeezed on both sides, then each word
    of at least ``FUZZY_MIN_LEN`` letters may differ by one edit (insertion,
    deletion, substitution or swap of two adjacent letters), never on the
    first letter.
    """
    hits = []
    tokens = None
    for lang, words in groups.items():
        for w in words:
            if not w:
                continue
            w = w.translate(ARABIC_UNIFY)
            if re.search(r"[a-z]", w):
                if re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", skeleton):
                    hits.append(w)
                elif lang in FUZZY_LANGS:
                    if tokens is None:
                        tokens = _TOKEN_RE.findall(skeleton)
                    if _fuzzy_phrase(tokens, w):
                        hits.append(w)
            elif w in skeleton:
                hits.append(w)
    return sorted(set(hits))


def _levenshtein(a: str, b: str) -> int:
    """Optimal-string-alignment distance (a swap of two adjacent letters costs 1)."""
    if a == b:
        return 0
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            cost = a[i - 1] != b[j - 1]
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[-1][-1]


def registered_domain(domain: str) -> str:
    parts = [p for p in domain.lower().strip(".").split(".") if p]
    if len(parts) <= 2:
        return ".".join(parts)
    if parts[-2] in {"co", "com", "gov", "org", "net", "ac", "edu"} and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    # fictitious multi-label shortener used in the corpus
    if ".".join(parts[-3:]) in L.SHORTENERS:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def brand_check(domain: str) -> str | None:
    """Return the protected brand imitated by ``domain`` or None."""
    reg = registered_domain(domain)
    tokens = re.split(r"[.\-_]", domain.lower())
    joined = domain.lower().replace("-", "").replace(".", "")
    for brand, info in L.BRANDS.items():
        if reg in info["official"]:
            return None
        hit = False
        if len(brand) <= 4:
            hit = brand in tokens
        else:
            hit = brand in joined or any(
                len(t) >= len(brand) - 1 and _levenshtein(t, brand) <= (1 if len(brand) < 8 else 2)
                for t in tokens
            )
        if hit:
            return brand
    return None


def parse_urls(clean: str) -> list[UrlInfo]:
    out: list[UrlInfo] = []
    for m in URL_RE.finditer(clean):
        raw = m.group(0).rstrip(".,;:!?)»\"'")
        if EMAIL_RE.search(clean[max(0, m.start() - 40) : m.end() + 1]) and "@" in clean[max(0, m.start() - 1) : m.start() + 1]:
            continue
        candidate = raw if re.match(r"https?://", raw, re.I) else "http://" + raw
        try:
            host = (urlsplit(candidate).hostname or "").lower()
        except ValueError:
            continue
        if not host or COMMON_FALSE_DOMAINS.match(host) and not re.fullmatch(r"\d+\.\d+\.\d+\.\d+", host):
            continue
        tld = host.rsplit(".", 1)[-1]
        if tld in NOT_A_DOMAIN_TLDS or "." not in host:
            continue
        info = UrlInfo(raw=raw, domain=host, registered=registered_domain(host))
        if info.registered in L.SHORTENERS or host in L.SHORTENERS:
            info.flags.append("url_shortener")
        if tld in L.SUSPICIOUS_TLDS:
            info.flags.append("suspicious_tld")
        if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", host) or "xn--" in host:
            info.flags.append("ip_or_punycode_url")
        if raw.lower().startswith("http://"):
            info.flags.append("insecure_http")
        if brand_check(host):
            info.flags.append("brand_lookalike")
        if host.count("-") >= 2 or "@" in raw:
            info.flags.append("suspicious_tld")
        out.append(info)
    return out


def extract(norm: Normalized) -> Features:
    sk = norm.skeleton
    flags = {name: 0 for name in FEATURE_NAMES}
    ev: dict[str, list[str]] = {}

    def setf(name: str, hits) -> None:
        if hits:
            flags[name] = 1
            ev[name] = list(hits)[:4]

    urls = parse_urls(norm.clean)
    setf("has_url", [u.domain for u in urls])
    for flag in ("url_shortener", "suspicious_tld", "ip_or_punycode_url", "insecure_http", "brand_lookalike"):
        setf(flag, [u.domain for u in urls if flag in u.flags])

    dj = PHONE_DJ_RE.findall(norm.clean)
    intl = PHONE_INTL_RE.findall(norm.clean)
    setf("phone_number", dj + intl)
    setf("foreign_phone", intl)
    setf("email_address", EMAIL_RE.findall(norm.clean))
    setf("money_amount", AMOUNT_RE.findall(sk))
    setf("ussd_code", USSD_RE.findall(norm.clean))

    setf("urgency", _match(sk, L.URGENCY))
    cred = _match(sk, L.CREDENTIAL)
    setf("credential_mention", cred)
    protective = _match(sk, L.PROTECTIVE)
    setf("protective_notice", protective)
    verbs = _match(sk, L.REQUEST_VERB)
    if cred and verbs and not protective:
        setf("credential_request", cred + verbs)
    setf("prize", _match(sk, L.PRIZE))
    fee = _match(sk, L.FEE)
    if "depot de" in fee and "garantie" not in sk and DEPOSIT_RECEIPT_RE.search(sk):
        fee = [w for w in fee if w != "depot de"]
    if fee and (flags["prize"] or flags["money_amount"] or _match(sk, L.JOB) or _match(sk, L.DELIVERY)
                or _match(sk, L.CHARITY)):
        setf("advance_fee", fee)
    setf("job_offer", _match(sk, L.JOB))
    # "Pay a fee to release money you received": fee + release purpose + an announced sum
    # (a receipt wording, a prize, or at least two amounts: the sum and the fee).
    release = _match(sk, L.RELEASE)
    if flags["advance_fee"] and release and (
            _match(sk, L.TRANSACTION) or flags["prize"] or len(AMOUNT_RE.findall(sk)) >= 2):
        setf("release_fee", release)
    inst = _match(sk, L.INSTITUTION)
    setf("institution_mention", inst)
    threat = _match(sk, L.THREAT)
    if inst and threat:
        setf("institution_threat", inst + threat)
    acct = _match(sk, L.ACCOUNT)
    if acct and threat:
        setf("account_threat", acct + threat)
    setf("delivery", _match(sk, L.DELIVERY))
    setf("charity", _match(sk, L.CHARITY))
    mm = _match(sk, L.MOBILE_MONEY)
    err = [w for w in mm if any(k in w for k in ("erreur", "mistake", "qalad", "خطا", "ghalat", "8alat",
                                                  "celi", "renvoy", "send it back", "wrong", "rembours",
                                                  "ارجع", "rja3"))]
    setf("mobile_money_error", err)
    setf("click_request", _match(sk, L.CLICK))
    setf("obfuscation", norm.obfuscation)

    # Genuine-looking transaction notice: amount + receipt/balance phrase and NO scam signal at all.
    tx = _match(sk, L.TRANSACTION)
    asks = (verbs and not protective) or _match(sk, L.CALL_REQUEST)
    scam_signal = any(flags[k] for k in TRANSACTION_BLOCKERS)
    if tx and flags["money_amount"] and not asks and not scam_signal:
        setf("transaction_notice", tx)

    suspicious = [u for u in urls if set(u.flags) - {"insecure_http"}]
    suspicious_domain = suspicious[0].registered if suspicious else (urls[0].registered if urls and (
        flags["credential_request"] or flags["prize"] or flags["urgency"]) else None)
    return Features(flags=flags, evidence=ev, urls=urls, suspicious_domain=suspicious_domain)


def rule_score(f: Features) -> float:
    s = sum(RULE_WEIGHTS.get(k, 0.0) for k, v in f.flags.items() if v)
    # combinations that are very typical of scams
    if f.flags["credential_request"] and (f.flags["has_url"] or f.flags["phone_number"] or f.flags["urgency"]):
        s += 0.2
    if f.flags["prize"] and f.flags["advance_fee"]:
        s += 0.25
    if f.flags["has_url"] and (f.flags["account_threat"] or f.flags["institution_threat"]):
        s += 0.2
    return max(0.0, min(1.0, s))
