"""WhatsApp Cloud API webhook - SKELETON, NOT TESTED against the real Meta service.

    export WHATSAPP_VERIFY_TOKEN=... WHATSAPP_ACCESS_TOKEN=... WHATSAPP_PHONE_NUMBER_ID=...
    python -m hubi whatsapp --port 8000

* GET  /webhook : Meta verification handshake (hub.mode / hub.verify_token / hub.challenge)
* POST /webhook : incoming messages -> Hubi -> reply via the Graph API
Text messages are handled. Images and audio are acknowledged with the
degradation message (media download through the Graph API is left as TODO).
Production also requires checking the X-Hub-Signature-256 header (app secret):
implemented below when WHATSAPP_APP_SECRET is set.
"""
from __future__ import annotations

import hashlib
import hmac
import logging
import os

from ..core import explain
from ..core.pipeline import analyze_text

try:  # optional dependency; module-level so that FastAPI can resolve the annotations
    from fastapi import FastAPI, HTTPException, Request
    from fastapi.responses import PlainTextResponse
except ImportError:  # pragma: no cover
    FastAPI = None

log = logging.getLogger(__name__)
GRAPH_URL = "https://graph.facebook.com/v21.0/{phone_id}/messages"


def extract_messages(payload: dict) -> list[dict]:
    """Return [{'from': wa_id, 'type': 'text'|'image'|'audio'|..., 'text': str|None}] from a webhook payload."""
    out = []
    for entry in payload.get("entry", []) or []:
        for change in entry.get("changes", []) or []:
            for m in (change.get("value", {}) or {}).get("messages", []) or []:
                out.append({"from": m.get("from"), "type": m.get("type"),
                            "text": (m.get("text") or {}).get("body")})
    return out


def answer(msg: dict) -> str:
    if msg["type"] == "text" and msg.get("text"):
        return analyze_text(msg["text"], channel="whatsapp", record=True).reply
    if msg["type"] == "image":
        return explain.multilingual("ocr_unavailable")
    if msg["type"] in ("audio", "voice"):
        return explain.multilingual("asr_unavailable")
    return explain.multilingual("empty")


def valid_signature(body: bytes, header: str | None) -> bool:
    secret = os.environ.get("WHATSAPP_APP_SECRET")
    if not secret:
        return True  # skeleton mode: documented as a limit
    if not header or not header.startswith("sha256="):
        return False
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, header[7:])


def create_app():
    if FastAPI is None:
        raise RuntimeError("fastapi n'est pas installé : pip install -r requirements.txt")
    app = FastAPI(title="Hubi WhatsApp webhook (squelette)")

    @app.get("/webhook")
    def verify(request: Request):
        q = request.query_params
        if q.get("hub.mode") == "subscribe" and q.get("hub.verify_token") == os.environ.get("WHATSAPP_VERIFY_TOKEN"):
            return PlainTextResponse(q.get("hub.challenge", ""))
        raise HTTPException(status_code=403, detail="verification failed")

    @app.post("/webhook")
    async def receive(request: Request):
        body = await request.body()
        if not valid_signature(body, request.headers.get("X-Hub-Signature-256")):
            raise HTTPException(status_code=403, detail="bad signature")
        payload = await request.json()
        replies = []
        for msg in extract_messages(payload):
            text = answer(msg)
            replies.append({"to": msg["from"], "text": text})
            await send(msg["from"], text)
        return {"status": "ok", "replies": len(replies)}

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


async def send(to: str | None, text: str) -> None:
    token, phone_id = os.environ.get("WHATSAPP_ACCESS_TOKEN"), os.environ.get("WHATSAPP_PHONE_NUMBER_ID")
    if not (token and phone_id and to):
        log.info("WhatsApp non configuré : réponse non envoyée (mode squelette)")
        return
    import httpx

    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.post(GRAPH_URL.format(phone_id=phone_id), headers={"Authorization": f"Bearer {token}"},
                              json={"messaging_product": "whatsapp", "to": to, "type": "text",
                                    "text": {"body": text[:4000]}})
        if r.status_code >= 300:
            log.warning("envoi WhatsApp en échec : HTTP %s", r.status_code)


def serve(port: int = 8000) -> None:
    import uvicorn

    uvicorn.run(create_app(), host="0.0.0.0", port=port)
