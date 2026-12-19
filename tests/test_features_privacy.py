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


def test_transaction_notice_somali_and_others():
    for t in ["D-Cash: Waxaad ka heshay 3 000 FDJ +253 99 72 18 04. Haraaga cusub 9 400 FDJ.",
              "D-Cash : vous avez envoyé 7 000 FDJ au +253 99 44 10 20. Solde disponible : 11 250 FDJ.",
              "D-Cash: تم تحويل 4 000 FDJ إلى +253 99 52 63 11. رصيدك الحالي 9 800 FDJ.",
              "D-Cash: You sent 9 000 DJF to +253 99 60 12 77. Available balance: 4 100 DJF."]:
        f = feats(t)
        assert f.flags["transaction_notice"] and not f.flags["advance_fee"], t


def test_forged_notice_with_any_request_is_not_a_transaction_notice():
    for t in ["Waxaad heshay 50 000 FDJ si qalad ah, dib ugu celi +253 99 18 27 36",
              "Vous avez reçu 45 000 FDJ par erreur. Renvoyez-les au +253 99 63 01 72",
              "You received 80 000 DJF. Click dcash-release.example to unlock",
              "Waxaad heshay 18 000 FDJ. Noo soo dir koodhka",
              "Vous avez reçu 20 000 FDJ. Appelez le +253 99 10 20 30 pour confirmer",
              "Waxaad heshay 20 000 FDJ, haraaga cusub 25 000 FDJ. Soo wac +253 99 10 20 30"]:
        assert not feats(t).flags["transaction_notice"], t
