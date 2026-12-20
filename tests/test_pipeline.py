import pytest

from hubi.core import explain
from hubi.core.classifier import Engine, combine, level_from_risk
from hubi.core.features import extract
from hubi.core.normalize import normalize
from hubi.core.pipeline import analyze_image, analyze_text, analyze_voice

SCAMS = [
    ("URGENT: votre compte D-Cash sera bloqué. Cliquez http://dcash-verif.test et envoyez votre code PIN", "fr"),
    ("Hambalyo! Waxaad ku guuleysatay 50 000 FDJ, bixi 2 000 FDJ khidmad +253 99 11 22 33", "so"),
    ("مبروك! رقمك ربح 100000 فرنك في السحب. ادفع رسوم 3000 فرنك إلى الرقم +999 12 345 6789", "ar"),
    ("Your parcel is held at customs. Pay a 2 000 DJF customs charge here postedj-track.invalid/pay", "en"),
]
LEGIT = [
    ("Maman, je rentre ce soir vers 20h, garde-moi un peu de riz.", "fr"),
    ("Hooyo, caawa saacad 8 ayaan imanayaa.", "so"),
    ("أمي سأعود الليلة حوالي الساعة 8", "ar"),
    ("Your D-Cash verification code is 4821. Do not share it with anyone.", "en"),
]


@pytest.mark.parametrize("text,lang", SCAMS)
def test_scams_flagged_in_user_language(text, lang):
    r = analyze_text(text)
    assert r.ok and r.level in {"high", "medium"}
    assert r.lang == lang
    assert explain.LEVEL_LABEL[r.level][lang] in r.reply
    assert 2 <= len(r.reasons) <= 4


@pytest.mark.parametrize("text,lang", LEGIT)
def test_legit_low_but_never_safe(text, lang):
    r = analyze_text(text)
    assert r.level == "low"
    assert explain.LEVEL_SUMMARY["low"][lang] in r.reply
    assert not explain.contains_safe_claim(r.reply, lang)
    assert 2 <= len(r.reasons) <= 4


def test_empty_input_degrades():
    r = analyze_text("   ", lang_hint="so")
    assert not r.ok and r.error == "empty" and "Wax qoraal" in r.reply


def test_rules_only_mode_works_without_model():
    e = Engine(None)
    pred, _ = e.predict("Envoyez votre code PIN au +253 99 00 11 22 vite")
    assert pred.mode == "rules_only" and pred.level == "high"


def test_risk_floor_for_credential_request_with_link():
    f = extract(normalize("send your PIN at dcash-secure.test"))
    assert combine(0.0, 0.0, f) >= 0.8
    assert level_from_risk(0.75) == "high" and level_from_risk(0.5) == "medium" and level_from_risk(0.1) == "low"


def test_never_safe_rule_all_templates():
    for lang in explain.LANGS:
        for level in ("high", "medium", "low"):
            for cat in list(explain.CATEGORY_NAME) + ["legit"]:
                text = explain.render(level, cat, ["x", "y"], lang)
                assert not explain.contains_safe_claim(text, lang), (lang, level, cat)
        for key in explain.REASONS:
            assert not explain.contains_safe_claim(explain.REASONS[key][lang], lang), key
        for key in explain.SYSTEM_MESSAGES:
            assert not explain.contains_safe_claim(explain.SYSTEM_MESSAGES[key][lang], lang), key


def test_safe_claim_detector():
    assert explain.contains_safe_claim("Ce message est sûr", "fr")
    assert explain.contains_safe_claim("This message is safe", "en")
    assert explain.contains_safe_claim("الرسالة آمنة", "ar")
    assert not explain.contains_safe_claim("Cliquez sur le lien", "fr")


def test_image_without_ocr_degrades_cleanly(monkeypatch):
    import hubi.adapters.ocr as ocr
    monkeypatch.setattr(ocr, "available", lambda: False)
    r = analyze_image(b"not-an-image", lang_hint="so")
    assert not r.ok and r.error == "ocr_unavailable" and "OCR" in r.reply


def test_image_with_caption_still_analysed(monkeypatch):
    import hubi.adapters.ocr as ocr
    monkeypatch.setattr(ocr, "available", lambda: False)
    r = analyze_image(b"", caption="Envoyez votre code PIN au +253 99 00 11 22")
    assert r.ok and r.level == "high"


def test_voice_without_asr_degrades_multilingual(monkeypatch):
    monkeypatch.delenv("HUBI_WHISPER_MODEL", raising=False)
    r = analyze_voice(b"\x00\x01")
    assert not r.ok and r.error == "asr_unavailable"
    # language unknown -> message in Somali, Arabic and French
    assert "cod" in r.reply and "الصوتية" in r.reply and "notes vocales" in r.reply


def test_voice_transcript_flow(monkeypatch):
    import hubi.adapters.asr as asr
    monkeypatch.setattr(asr, "audio_to_text", lambda data, suffix=".ogg": asr.AsrResult(
        ok=True, text="Fadlan noo soo dir pin-ka degdeg", lang="so", confidence=0.4))
    r = analyze_voice(b"fake")
    assert r.ok and r.input_type == "voice" and r.lang == "so" and r.level == "high"
    assert "Qoraalka la fahmay" in r.reply


def test_llm_layer_off_by_default():
    r = analyze_text("Envoyez votre code PIN")
    assert r.llm_used is False


def test_real_ocr_when_available():
    import io

    import hubi.adapters.ocr as ocr
    if not ocr.available():
        pytest.skip("tesseract/pytesseract non installés (module optionnel)")
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (900, 160), "white")
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=30)
    d.text((20, 20), "URGENT: envoyez votre code PIN", fill="black", font=font)
    d.text((20, 80), "au +253 99 12 34 56 avant minuit", fill="black", font=font)
    buf = io.BytesIO()
    img.save(buf, "PNG")
    r = analyze_image(buf.getvalue())
    assert r.ok and r.input_type == "image" and r.level == "high"
    assert "Texte compris" in r.reply


def test_somali_payment_notification_is_low_risk():
    r = analyze_text("SahalPay: waxaad heshay 25 000 FDJ +253 99 41 60 86. Haraaga cusub: 25 000 FDJ. Tix TX21719.")
    assert r.lang == "so" and r.level == "low"
    assert explain.REASONS["transaction_notice"]["so"] in r.reply
    assert not explain.contains_safe_claim(r.reply, "so")


def test_forged_notification_still_flagged():
    r = analyze_text("D-Cash: Waxaad heshay 50 000 FDJ. Waxaa si qalad ah laguugu soo diray, fadlan dib ugu celi +253 99 18 27 36 hadda.")
    assert r.level in {"high", "medium"} and r.category == "mobile_money_fraud"


def test_arabic_release_fee_scam_is_flagged_with_reason():
    from hubi.core import explain
    r = analyze_text("عاجل: استلمت 70 000 فرنك. ادفع 2 000 فرنك رسوم فورا لتحرير المبلغ.", use_llm=False)
    assert r.level == "high" and r.category in {"mobile_money_fraud", "fake_prize"}  # category comes from the model
    assert explain.REASONS["release_fee"]["ar"] in r.reply
