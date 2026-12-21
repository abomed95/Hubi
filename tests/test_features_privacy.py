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


def test_somali_typo_tolerance_matches_misspelt_phrases():
    from hubi.core.features import _match
    groups = {"so": ["waxaad heshay", "haraaga cusub", "koodhka", "dib ii soo celi", "khidmad"]}
    assert "waxaad heshay" in _match("waxad heshay 6 000 fdj", groups)      # long vowel written single
    assert "waxaad heshay" in _match("waxaad hesahy 2 500", groups)          # swapped letters
    assert "haraaga cusub" in _match("haraga cusbu 7 900", groups)
    assert "koodhka" in _match("koodhak ii soo dir", groups)
    assert "dib ii soo celi" in _match("fadlan dib ii so celi", groups)
    assert "khidmad" in _match("bixi khidmd 3 000", groups)


def test_somali_typo_tolerance_is_bounded():
    from hubi.core.features import _match
    assert _match("haddii aad rabto", {"so": ["hadda"]}) == []             # short words: exact only
    assert _match("xaalad degdeg ah", {"so": ["qalad"]}) == []              # never on the first letter
    assert _match("cusbuuc", {"so": ["haraaga cusub"]}) == []               # phrases need every word
    assert _match("vous avez recu", {"fr": ["vous avez recu"]}) == ["vous avez recu"]
    assert _match("vous avez recue", {"fr": ["vous avez recu"]}) == []      # no fuzziness outside Somali


def test_misspelt_somali_notification_is_low_and_forged_one_is_flagged():
    from hubi.core.pipeline import analyze_text
    ok = analyze_text("D-Cash: Waxad heshay 6 000 FDJ +253 99 41 22 10. Haragaa cusub 14 200 FDJ.", use_llm=False)
    assert ok.level == "low" and "transaction_notice" in ok.features
    bad = analyze_text("Waxaad heshay 40 000 FDJ si qald ah. Fadlan dib ii so celi +253 99 81 14 52 hada.",
                       use_llm=False)
    assert bad.level in {"medium", "high"}


def test_urgency_alone_does_not_block_a_transaction_notice():
    f = feats("Urgent: SahalPay: waxaad heshay 7 500 FDJ +253 99 14 22 63. Haraaga cusub 19 000 FDJ.")
    assert f.flags["urgency"] and f.flags["transaction_notice"]
    g = feats("URGENT: You received 55 000 DJF by mistake. Send it back now to +253 99 93 12 08.")
    assert not g.flags["transaction_notice"]
    h = feats("Urgent : vous avez reçu 40 000 FDJ. Appelez vite le +999 41 300 2211 pour confirmer.")
    assert not h.flags["transaction_notice"]


def test_french_deposit_receipt_is_not_an_advance_fee():
    assert not feats("D-Cash : dépôt de 5 000 FDJ effectué. Solde disponible : 8 250 FDJ.").flags["advance_fee"]
    assert not feats("Bonjour, j'ai fait le dépôt de 2 000 FDJ pour la tontine.").flags["advance_fee"]
    assert feats("Effectuez un dépôt de 3 000 FDJ pour débloquer votre gain.").flags["advance_fee"]
    assert feats("Dépôt de garantie de 10 000 FDJ effectué avant signature, envoyez au +999 41 220 3344.").flags["advance_fee"]


def test_release_fee_scam_in_arabic_and_others():
    for t in ["عاجل: استلمت 70 000 فرنك. ادفع 2 000 فرنك رسوم فورا لتحرير المبلغ.",
              "You received 60 000 DJF but it is on hold. Pay a 1 500 DJF release fee to unlock it.",
              "Waxaad heshay 50 000 FDJ oo xiran. Bixi 1 000 FDJ khidmad si lacagta laguu sii daayo."]:
        assert feats(t).flags["release_fee"], t
    # a fee mentioned without any "release" purpose, or a single amount, is not this pattern
    assert not feats("تذكير: فاتورة الكهرباء 3 200 فرنك. يرجى الدفع قبل 30 ديسمبر.").flags["release_fee"]
    assert not feats("يرجى الحضور لاستلام البطاقة ودفع رسوم 500 فرنك في الوكالة.").flags["release_fee"]


def test_arabic_withdrawal_is_not_a_prize_draw():
    assert not feats("SahalPay: تم سحب 5 000 فرنك من الوكيل 3301. رسوم السحب 50 فرنك.").flags["prize"]
    assert not feats("D-Cash: عملية سحب نقدي بقيمة 10 000 فرنك ناجحة.").flags["prize"]
    assert feats("مبروك! رقمك فاز في السحب الشهري بمبلغ 300 000 فرنك.").flags["prize"]
    assert feats("مبروك! رقمك ربح 50 000 فرنك في سحب DjibTel.").flags["prize"]
