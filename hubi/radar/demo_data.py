"""SYNTHETIC demo events for the radar dashboard (fixed seed, flagged synthetic=1).

These numbers are invented to show how the dashboard works; they do not
describe the real scam situation in Djibouti.
"""
from __future__ import annotations

import math
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import store

SEED = 253
CATEGORY_BASE = {  # mean reports per day at the start of the window
    "mobile_money_fraud": 6.0,
    "pin_otp_theft": 5.0,
    "fake_prize": 4.0,
    "impersonation": 3.0,
    "fake_job": 1.5,        # rising trend (e.g. seasonal fake visa offers)
    "fake_delivery": 2.0,
    "fake_charity": 1.0,    # spike after a fictitious flood event
}
LANG_WEIGHTS = {"so": 0.45, "fr": 0.25, "ar": 0.2, "en": 0.1}
CHANNEL_WEIGHTS = {"telegram": 0.5, "whatsapp": 0.35, "simulator": 0.15}
DOMAINS = {
    "mobile_money_fraud": ["dcash-refund.test", "sahalpay-verif.invalid", None, None],
    "pin_otp_theft": ["dcash-secure.test", "djibtel-login.example", None],
    "fake_prize": ["lnk.test", "telehorn-bonus.example", "cut.example"],
    "impersonation": ["anc-verification.test", "hornbank-login.example", "update-sim.invalid"],
    "fake_job": ["jobs-dubai.invalid", "work-home.test"],
    "fake_delivery": ["postedj-track.invalid", "colis-dj.test"],
    "fake_charity": ["aide-familles.test", "go2.invalid"],
}


def _pick(rng: random.Random, weights: dict) -> str:
    return rng.choices(list(weights), weights=list(weights.values()))[0]


def _poisson(rng: random.Random, lam: float) -> int:
    l, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= l:
            return k
        k += 1


def seed_demo(days: int = 45, path: Path | None = None, seed: int = SEED, end: datetime | None = None) -> int:
    rng = random.Random(seed)
    end = (end or datetime.now(timezone.utc)).replace(minute=0, second=0, microsecond=0)
    events: list[dict] = []
    for d in range(days):
        day = end - timedelta(days=days - 1 - d)
        progress = d / max(1, days - 1)
        for cat, base in CATEGORY_BASE.items():
            lam = base
            if cat == "fake_job":
                lam = base * (1 + 2.5 * progress)
            if cat == "fake_charity" and days - 12 <= d <= days - 6:
                lam = base * 5
            if day.weekday() == 4:  # Friday: fewer reports
                lam *= 0.7
            for _ in range(_poisson(rng, lam)):
                when = day.replace(hour=rng.randint(7, 22))
                score = round(min(1.0, max(0.4, rng.gauss(0.82, 0.1))), 2)
                level = "high" if score >= 0.7 else "medium"
                events.append(dict(category=cat, lang=_pick(rng, LANG_WEIGHTS), channel=_pick(rng, CHANNEL_WEIGHTS),
                                   level=level, score=score, domain=rng.choice(DOMAINS[cat]), synthetic=True,
                                   when=when))
        for _ in range(_poisson(rng, 8)):  # low-risk checks (people verifying legit messages)
            events.append(dict(category="legit", lang=_pick(rng, LANG_WEIGHTS), channel=_pick(rng, CHANNEL_WEIGHTS),
                               level="low", score=round(rng.uniform(0.0, 0.35), 2), synthetic=True,
                               when=day.replace(hour=rng.randint(7, 22))))
    return store.record_many(events, path=path)


def ensure_demo(path: Path | None = None, small_db: int = 50) -> int:
    """Seed SYNTHETIC demo data when the database is (almost) empty and holds no demo data yet.

    A production database (more than ``small_db`` events) is never touched, and
    ``HUBI_RADAR_DEMO=0`` disables seeding entirely. Returns the number of events.
    """
    import os

    if os.environ.get("HUBI_RADAR_DEMO", "1") != "0":
        with store.connect(path) as con:
            n, synth = con.execute("SELECT COUNT(*), COALESCE(SUM(synthetic), 0) FROM events").fetchone()
        if synth == 0 and n < small_db:
            seed_demo(path=path)
    return store.count_events(path)
