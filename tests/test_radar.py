from datetime import datetime, timedelta, timezone

from hubi.core.pipeline import analyze_text
from hubi.radar import store
from hubi.radar.demo_data import seed_demo


def test_record_never_stores_raw_text(tmp_path):
    raw = "Envoyez votre code PIN au +253 77 12 34 56 sur http://dcash-verif.test/login"
    analyze_text(raw, channel="telegram", record=True)
    with store.connect() as con:
        rows = con.execute("SELECT * FROM events").fetchall()
        cols = [d[0] for d in con.execute("SELECT * FROM events").description]
    assert len(rows) == 1
    row = dict(zip(cols, rows[0]))
    assert row["redacted_text"] is None
    assert row["domain"] == "dcash-verif.test"
    assert row["ts_hour"].endswith(":00")
    dump = " ".join(str(v) for v in rows[0])
    assert "77 12 34 56" not in dump and "PIN" not in dump


def test_redacted_text_option(monkeypatch):
    monkeypatch.setenv("HUBI_STORE_REDACTED_TEXT", "1")
    analyze_text("Envoyez votre code PIN au +253 77 12 34 56", channel="cli", record=True)
    with store.connect() as con:
        (txt,) = con.execute("SELECT redacted_text FROM events").fetchone()
    assert "[TEL]" in txt and "77 12" not in txt


def test_min_group_threshold():
    now = datetime.now(timezone.utc)
    for _ in range(2):
        store.record_event("fake_job", "so", "telegram", "high", 0.9, domain="rare.test", when=now)
    for _ in range(3):
        store.record_event("fake_prize", "fr", "telegram", "high", 0.8, domain="lnk.test", when=now)
    cats = dict((c, n) for c, n, _ in store.by_category())
    assert cats == {"fake_prize": 3}  # fake_job (2 reports) is hidden
    assert [d for d, *_ in store.top_domains()] == ["lnk.test"]
    csv_text = store.export_csv()
    assert "fake_prize" in csv_text and "fake_job" not in csv_text and "rare.test" not in csv_text


def test_low_risk_excluded_from_scam_aggregates():
    now = datetime.now(timezone.utc)
    for _ in range(5):
        store.record_event("legit", "fr", "cli", "low", 0.05, when=now)
    assert store.by_category() == []


def test_demo_seed_and_trends():
    n = seed_demo(days=30)
    assert n > 300 and store.count_events() == n
    assert store.by_category_day() and store.by_lang() and store.top_domains()
    tr = store.trends()
    assert tr and all("change_pct" in t for t in tr)
    # demo events are flagged synthetic
    with store.connect() as con:
        assert con.execute("SELECT MIN(synthetic) FROM events").fetchone()[0] == 1


def test_ensure_demo_seeds_small_db_once(monkeypatch):
    from hubi.radar.demo_data import ensure_demo
    store.record_event("fake_prize", "fr", "simulator", "high", 0.9)
    n = ensure_demo()
    assert n > 300
    assert ensure_demo() == n  # idempotent
    monkeypatch.setenv("HUBI_RADAR_DEMO", "0")
    store.clear()
    assert ensure_demo() == 0
