import hashlib
import hmac
import json

from hubi.adapters import telegram_bot as tb
from hubi.adapters import whatsapp_webhook as wa
from hubi.radar import store


def test_telegram_language_choice():
    ud = {}
    assert tb.user_lang(ud, "so-DJ") == "so"
    assert tb.user_lang(ud, "de") is None
    assert "Soomaali" in tb.set_lang(ud, "so") and tb.user_lang(ud, "fr") == "so"
    assert tb.set_lang(ud, "auto").startswith("✅ auto") and "lang" not in ud


def test_telegram_reply_records_anonymised_event():
    ud = {}
    res = tb.reply_for_text("Envoyez votre code PIN au +253 99 12 34 56 immédiatement", ud, "fr")
    assert res.level == "high" and "RISQUE" in res.reply
    assert store.count_events() == 1


def test_telegram_forced_language():
    ud = {"lang": "ar"}
    res = tb.reply_for_text("Envoyez votre code PIN au +253 99 12 34 56", ud)
    assert res.lang == "ar" and "خطر" in res.reply


def test_telegram_application_builds_offline():
    app = tb.build_application("123456:TEST-TOKEN-NOT-REAL")
    assert len(app.handlers[0]) >= 6


def test_telegram_run_without_token(monkeypatch, capsys):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    assert tb.run() == 2
    assert "TELEGRAM_BOT_TOKEN" in capsys.readouterr().out


PAYLOAD = {"entry": [{"changes": [{"value": {"messages": [
    {"from": "999000111", "type": "text", "text": {"body": "Hambalyo! Waxaad ku guuleysatay 50 000 FDJ, bixi 2 000 FDJ khidmad"}},
    {"from": "999000111", "type": "audio"}]}}]}]}


def test_whatsapp_extract_and_answer():
    msgs = wa.extract_messages(PAYLOAD)
    assert [m["type"] for m in msgs] == ["text", "audio"]
    assert "KHATAR" in wa.answer(msgs[0])
    assert "notes vocales" in wa.answer(msgs[1])


def test_whatsapp_fastapi_routes(monkeypatch):
    from fastapi.testclient import TestClient
    monkeypatch.setenv("WHATSAPP_VERIFY_TOKEN", "verif")
    monkeypatch.setenv("WHATSAPP_APP_SECRET", "s3cret")
    c = TestClient(wa.create_app())
    assert c.get("/webhook", params={"hub.mode": "subscribe", "hub.verify_token": "verif", "hub.challenge": "42"}).text == "42"
    assert c.get("/webhook", params={"hub.mode": "subscribe", "hub.verify_token": "bad"}).status_code == 403
    body = json.dumps(PAYLOAD).encode()
    sig = "sha256=" + hmac.new(b"s3cret", body, hashlib.sha256).hexdigest()
    assert c.post("/webhook", content=body, headers={"X-Hub-Signature-256": "sha256=00"}).status_code == 403
    r = c.post("/webhook", content=body, headers={"X-Hub-Signature-256": sig, "Content-Type": "application/json"})
    assert r.status_code == 200 and r.json()["replies"] == 2
