from hubi.core.language_id import identify
from hubi.core.normalize import normalize


def test_spaced_letters_and_defang():
    n = normalize("Envoyez le c o d e P.I.N sur hxxp://dcash-verif[.]test")
    assert "code pin" in n.skeleton
    assert "http://dcash-verif.test" in n.clean
    assert "spaced_letters" in n.obfuscation and "defanged_link" in n.obfuscation


def test_zero_width_and_leet():
    n = normalize("Vous av\u200bez ga\u200bgné, cl1quez")
    assert "\u200b" not in n.clean
    assert "invisible_chars" in n.obfuscation
    assert "cliquez" in n.skeleton


def test_reference_codes_are_not_leetspeak():
    n = normalize("Ref TX4821 promo2026 dans 24h")
    assert n.obfuscation == []


def test_arabic_normalisation():
    n = normalize("الرَّقمُ السِّرّي أرسلـــه")
    assert n.skeleton == "الرقم السري ارسله"


def test_language_identification():
    cases = {
        "Félicitations vous avez gagné un lot, envoyez le code": "fr",
        "Hambalyo! Waxaad ku guuleysatay abaalmarin, fadlan soo dir koodhka": "so",
        "مبروك ربحت جائزة ارسل الرمز": "ar",
        "Congratulations you won, click the link": "en",
        "salam habibi 3ndak jaiza, rasel el code": "ar",  # arabizi -> answer in Arabic
    }
    for text, lang in cases.items():
        assert identify(text).lang == lang, text


def test_arabizi_flag_and_default():
    assert identify("salam habibi 3ndak jaiza").arabizi
    assert identify("12345").lang == "fr"
    assert identify("ok", hint="so").lang in {"so", "fr"}
