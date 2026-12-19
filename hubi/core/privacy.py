"""Removal of personal data before anything is stored or logged.

Hubi never stores the raw message. Even the optional (disabled by default)
"redacted text" mode goes through :func:`redact` first.
"""
from __future__ import annotations

import re

from .features import registered_domain

EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){2,7}(?:\s?[A-Z0-9]{1,4})?\b")
PHONE_DJ = re.compile(r"(?:\+|00)\s?253[\s.-]?(?:\d[\s.-]?){7}\d|\b77[\s.-]?\d{2}[\s.-]?\d{2}[\s.-]?\d{2}\b")
PHONE_ANY = re.compile(r"(?:\+|00)\s?\d{1,3}[\s.-]?(?:\d[\s.-]?){6,11}\d")
LONG_DIGITS = re.compile(r"(?<![\w])\d(?:[\s.-]?\d){5,}(?![\w])")
# Arabic-Indic digits too
ARABIC_DIGITS = re.compile(r"[٠-٩۰-۹]{6,}")


def redact(text: str) -> str:
    """Replace e-mails, IBANs, phone numbers (+253 and others) and long digit runs."""
    if not text:
        return ""
    t = EMAIL.sub("[EMAIL]", text)
    t = IBAN.sub("[IBAN]", t)
    t = PHONE_DJ.sub("[TEL]", t)
    t = PHONE_ANY.sub("[TEL]", t)
    t = ARABIC_DIGITS.sub("[NUM]", t)
    t = LONG_DIGITS.sub("[NUM]", t)
    return t


def normalize_domain(domain: str | None) -> str | None:
    """Keep only the registered domain, lower-case, without scheme/path/user info."""
    if not domain:
        return None
    d = domain.lower().strip()
    d = re.sub(r"^[a-z]+://", "", d)
    d = d.split("/")[0].split("@")[-1].split(":")[0]
    if not d or "." not in d:
        return None
    return registered_domain(d)


def round_timestamp_to_hour(iso_ts: str) -> str:
    """'2026-12-19T18:44:12' -> '2026-12-19T18:00' (reduces re-identification)."""
    return iso_ts[:13] + ":00"
