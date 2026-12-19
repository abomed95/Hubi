"""SQLite store of ANONYMISED scam-report events for the national radar.

Stored per event: category, language, channel, risk level, rounded score,
timestamp rounded to the hour, normalised suspicious domain (if any),
and a synthetic flag. NEVER the raw message.

Option ``HUBI_STORE_REDACTED_TEXT=1`` (disabled by default) additionally keeps
a *redacted* version of the text (phones, e-mails, IBAN, long numbers removed),
for analysts, only when the ANC legal basis allows it.

Aggregates are only exposed for groups of at least ``MIN_GROUP`` reports.
"""
from __future__ import annotations

import csv
import io
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from ..core.privacy import normalize_domain, redact, round_timestamp_to_hour

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB = ROOT / "data" / "radar.sqlite"
MIN_GROUP = 3

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts_hour TEXT NOT NULL,
    day TEXT NOT NULL,
    category TEXT NOT NULL,
    lang TEXT NOT NULL,
    channel TEXT NOT NULL,
    level TEXT NOT NULL,
    score REAL NOT NULL,
    domain TEXT,
    synthetic INTEGER NOT NULL DEFAULT 0,
    redacted_text TEXT
);
CREATE INDEX IF NOT EXISTS idx_events_day ON events(day);
"""

ALLOWED_CHANNELS = {"telegram", "whatsapp", "simulator", "cli", "api", "synthetic"}


def db_path() -> Path:
    return Path(os.environ.get("HUBI_RADAR_DB", DEFAULT_DB))


@contextmanager
def connect(path: Path | None = None):
    p = Path(path or db_path())
    p.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(p)
    try:
        con.executescript(SCHEMA)
        yield con
        con.commit()
    finally:
        con.close()


def _row(category: str, lang: str, channel: str, level: str, score: float, domain: str | None = None,
         text: str | None = None, synthetic: bool = False, when: datetime | None = None) -> tuple:
    when = when or datetime.now(timezone.utc)
    ts_hour = round_timestamp_to_hour(when.strftime("%Y-%m-%dT%H:%M:%S"))
    channel = channel if channel in ALLOWED_CHANNELS else "api"
    keep_text = os.environ.get("HUBI_STORE_REDACTED_TEXT", "0") == "1"
    redacted = redact(text)[:500] if (keep_text and text) else None
    return (ts_hour, ts_hour[:10], category, lang, channel, level, round(float(score), 2),
            normalize_domain(domain), int(synthetic), redacted)


INSERT = ("INSERT INTO events(ts_hour, day, category, lang, channel, level, score, domain, synthetic, redacted_text)"
          " VALUES (?,?,?,?,?,?,?,?,?,?)")


def record_event(category: str, lang: str, channel: str, level: str, score: float,
                 domain: str | None = None, text: str | None = None, synthetic: bool = False,
                 when: datetime | None = None, path: Path | None = None) -> None:
    """Store one anonymised event. ``text`` is ignored unless the redacted-text option is on."""
    with connect(path) as con:
        con.execute(INSERT, _row(category, lang, channel, level, score, domain, text, synthetic, when))


def record_many(events: list[dict], path: Path | None = None) -> int:
    """Batch insert (same fields as :func:`record_event`)."""
    with connect(path) as con:
        con.executemany(INSERT, [_row(**e) for e in events])
    return len(events)


def _query(sql: str, params=(), path: Path | None = None) -> list[tuple]:
    with connect(path) as con:
        return con.execute(sql, params).fetchall()


SCAM_FILTER = "level != 'low'"


def count_events(path: Path | None = None) -> int:
    return _query("SELECT COUNT(*) FROM events", path=path)[0][0]


def by_category_day(path: Path | None = None, min_group: int = MIN_GROUP) -> list[tuple]:
    return _query(f"SELECT day, category, COUNT(*) n FROM events WHERE {SCAM_FILTER} "
                  "GROUP BY day, category HAVING n >= ? ORDER BY day", (min_group,), path)


def by_category(path: Path | None = None, min_group: int = MIN_GROUP) -> list[tuple]:
    return _query(f"SELECT category, COUNT(*) n, ROUND(AVG(score),2) FROM events WHERE {SCAM_FILTER} "
                  "GROUP BY category HAVING n >= ? ORDER BY n DESC", (min_group,), path)


def by_lang(path: Path | None = None, min_group: int = MIN_GROUP) -> list[tuple]:
    return _query(f"SELECT lang, COUNT(*) n FROM events WHERE {SCAM_FILTER} "
                  "GROUP BY lang HAVING n >= ? ORDER BY n DESC", (min_group,), path)


def by_channel(path: Path | None = None, min_group: int = MIN_GROUP) -> list[tuple]:
    return _query(f"SELECT channel, COUNT(*) n FROM events WHERE {SCAM_FILTER} "
                  "GROUP BY channel HAVING n >= ? ORDER BY n DESC", (min_group,), path)


def top_domains(limit: int = 10, path: Path | None = None, min_group: int = MIN_GROUP) -> list[tuple]:
    return _query(f"SELECT domain, COUNT(*) n, MAX(day) last_seen FROM events WHERE {SCAM_FILTER} "
                  "AND domain IS NOT NULL GROUP BY domain HAVING n >= ? ORDER BY n DESC LIMIT ?",
                  (min_group, limit), path)


def trends(window: int = 7, path: Path | None = None, min_group: int = MIN_GROUP) -> list[dict]:
    """Per category: reports over the last ``window`` days vs the previous ``window`` days."""
    rows = _query(f"SELECT MAX(day) FROM events WHERE {SCAM_FILTER}", path=path)
    if not rows or rows[0][0] is None:
        return []
    last = datetime.strptime(rows[0][0], "%Y-%m-%d")
    from datetime import timedelta

    cur_start = (last - timedelta(days=window - 1)).strftime("%Y-%m-%d")
    prev_start = (last - timedelta(days=2 * window - 1)).strftime("%Y-%m-%d")
    data = _query(
        f"SELECT category, SUM(day >= ?) cur, SUM(day < ? AND day >= ?) prev FROM events "
        f"WHERE {SCAM_FILTER} GROUP BY category", (cur_start, cur_start, prev_start), path)
    out = []
    for cat, cur, prev in data:
        cur, prev = int(cur or 0), int(prev or 0)
        if cur < min_group and prev < min_group:
            continue
        change = None if prev < min_group else round(100.0 * (cur - prev) / prev, 1)
        out.append({"category": cat, "last_7d": cur if cur >= min_group else None,
                    "previous_7d": prev if prev >= min_group else None, "change_pct": change})
    return sorted(out, key=lambda r: -(r["last_7d"] or 0))


def export_csv(path: Path | None = None, min_group: int = MIN_GROUP) -> str:
    """Aggregated CSV for the ANC (no individual event)."""
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["# Hubi radar - agrégats anonymisés (groupes >= %d signalements)" % min_group])
    w.writerow(["day", "category", "lang", "channel", "reports", "avg_score", "synthetic_share"])
    rows = _query(
        f"SELECT day, category, lang, channel, COUNT(*) n, ROUND(AVG(score),2), ROUND(AVG(synthetic),2) "
        f"FROM events WHERE {SCAM_FILTER} GROUP BY day, category, lang, channel HAVING n >= ? "
        "ORDER BY day, category", (min_group,), path)
    w.writerows(rows)
    return buf.getvalue()


def clear(path: Path | None = None) -> None:
    with connect(path) as con:
        con.execute("DELETE FROM events")
