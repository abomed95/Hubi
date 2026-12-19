from hubi.core.features import brand_check, extract, rule_score
from hubi.core.normalize import normalize
from hubi.core.privacy import normalize_domain, redact


def feats(t):
    return extract(normalize(t))


def test_credential_request_vs_protective_notice():
    f = feats("Service client: envoyez-nous le code de confirmation reçu")
    assert f.flags["credential_request"] == 1
    g = feats("Votre code de vérification est 4821. Ne le partagez avec personne.")
    assert g.flags["credential_request"] == 0 and g.flags["protective_notice"] == 1
    assert rule_score(g) == 0.0


def test_brand_lookalike_and_official_domain():
    assert brand_check("dcash-verif.test") == "dcash"
    assert brand_check("dcahs-secure.example") == "dcash"  # typosquat
    assert brand_check("dcash.example") is None            # official (fictitious) domain
    assert brand_check("finance.example") is None          # 'anc' inside a word is not the ANC


def test_url_flags():
    f = feats("Réclamez ici lnk.test/ab12 avant minuit")
    assert f.flags["url_shortener"] and f.flags["urgency"]
    assert f.suspicious_domain == "lnk.test"


def test_arabic_and_somali_features():
    assert feats("مبروك ربحت جائزة ادفع رسوم التسجيل").flags["advance_fee"]
    assert feats("Fadlan noo soo dir pin-ka").flags["credential_request"]


def test_foreign_phone():
    f = feats("Appelez le +999 12 345 6789")
    assert f.flags["foreign_phone"] and f.flags["phone_number"]


def test_redact_personal_data():
    t = "Appelle +253 77 12 34 56 ou 77 98 76 54, mail jean@exemple.dj, IBAN DJ12 3456 7890 1234 5678 90, carte 4970123412341234"
    r = redact(t)
    for secret in ["77 12 34 56", "98 76 54", "jean@exemple.dj", "3456 7890", "4970123412341234"]:
        assert secret not in r
    assert "[TEL]" in r and "[EMAIL]" in r


def test_normalize_domain():
    assert normalize_domain("HTTP://Login.DCash-Verif.TEST/path?x=1") == "dcash-verif.test"
    assert normalize_domain(None) is None
    assert normalize_domain("pas un domaine") is None
