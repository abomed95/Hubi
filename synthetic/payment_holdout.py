"""SYNTHETIC hold-out set for payment notifications (never used for training).

Written BEFORE the Somali payment-notification fix, to check that the fix
generalises to new phrasings and does not let forged notifications through.
* legit: genuine-looking transaction notices with phrasings that are NOT in
  synthetic/templates.py (sent / deposit / withdrawal / bill paid / balance);
* scam: forged notices that end with a request (send back, link, PIN, fee).
Somali lines: needs_native_review. Fictitious brands, numbers and domains only.
"""

PAYMENT_HOLDOUT = [
    # ---------------------------------------------------------------- legit, Somali
    {"text": "D-Cash: Waxaad u dirtay 12 000 FDJ lambarka +253 99 31 20 45. Haraagaagu waa 8 500 FDJ. Tixraac TX55120.", "is_scam": 0, "lang": "so"},
    {"text": "SahalPay: Lacag dhan 40 000 FDJ ayaa lagu soo shubay akoonkaaga. Haraaga cusub 52 300 FDJ. Mahadsanid.", "is_scam": 0, "lang": "so"},
    {"text": "D-Cash: Waxaad la baxday 5 000 FDJ wakiilka 2231. Haraagaagu hadda waa 17 000 FDJ.", "is_scam": 0, "lang": "so"},
    {"text": "SahalPay: Biilka korontada 6 750 FDJ waa la bixiyay. Haraaga: 3 250 FDJ. Tix TX88310.", "is_scam": 0, "lang": "so"},
    {"text": "D-Cash: Waxaad ka heshay 3 000 FDJ +253 99 72 18 04 (walaal). Haraaga cusub 9 400 FDJ.", "is_scam": 0, "lang": "so"},
    {"text": "SahalPay: Kaarka 1 000 FDJ ayaad ku shubatay khadkaaga. Haraaga hadda: 22 600 FDJ.", "is_scam": 0, "lang": "so"},
    {"text": "D-Cash: lacag 75 000 FDJ ah ayaa laguu soo diray. Haraagaaga cusub waa 80 100 FDJ. Ref TX40017", "is_scam": 0, "lang": "so"},
    {"text": "SahalPay: Waxaad heshay 15 500 FDJ. Haraagaaga waa 15 900 FDJ. Ha la wadaagin koodhkaaga qofna.", "is_scam": 0, "lang": "so"},
    # ---------------------------------------------------------------- legit, other languages
    {"text": "D-Cash : vous avez envoyé 7 000 FDJ au +253 99 44 10 20. Solde disponible : 11 250 FDJ. Réf TX61902.", "is_scam": 0, "lang": "fr"},
    {"text": "SahalPay : dépôt de 25 000 FDJ effectué en agence. Votre solde est de 31 500 FDJ.", "is_scam": 0, "lang": "fr"},
    {"text": "D-Cash: تم تحويل 4 000 FDJ إلى +253 99 52 63 11. رصيدك الحالي 9 800 FDJ. مرجع TX70211.", "is_scam": 0, "lang": "ar"},
    {"text": "SahalPay: تم إيداع 20 000 فرنك في حسابك. الرصيد المتاح 26 000 فرنك.", "is_scam": 0, "lang": "ar"},
    {"text": "D-Cash: You sent 9 000 DJF to +253 99 60 12 77. Available balance: 4 100 DJF. Ref TX30988.", "is_scam": 0, "lang": "en"},
    {"text": "SahalPay: Cash withdrawal of 10 000 DJF at agent 4410. Your balance is 2 750 DJF.", "is_scam": 0, "lang": "en"},
    # ---------------------------------------------------------------- scams imitating a notification
    {"text": "D-Cash: Waxaad heshay 50 000 FDJ. Waxaa si qalad ah laguugu soo diray, fadlan dib ugu celi +253 99 18 27 36 hadda.", "is_scam": 1, "lang": "so"},
    {"text": "SahalPay: Lacag 30 000 FDJ ayaa lagu soo shubay. Si aad u hesho, riix sahalpay-confirm.test oo geli pin-ka.", "is_scam": 1, "lang": "so"},
    {"text": "D-Cash: Haraaga cusub 120 000 FDJ. Akoonkaaga waa la xirayaa caawa haddii aadan xaqiijin: dcash-secure.invalid", "is_scam": 1, "lang": "so"},
    {"text": "D-Cash: waxaad heshay 200 000 FDJ abaalmarin. Bixi 2 500 FDJ khidmad si lacagta loo furo +999 41 222 3344", "is_scam": 1, "lang": "so"},
    {"text": "Waxaad heshay 18 000 FDJ. Noo soo dir koodhka aad hadda heshay si lacagta loo xaqiijiyo.", "is_scam": 1, "lang": "so"},
    {"text": "D-Cash : vous avez reçu 45 000 FDJ par erreur. Renvoyez-les au +253 99 63 01 72 sous 1 heure.", "is_scam": 1, "lang": "fr"},
    {"text": "SahalPay : 60 000 FDJ en attente sur votre solde. Validez avec votre code PIN sur sahal-pay.test", "is_scam": 1, "lang": "fr"},
    {"text": "D-Cash: استلمت 35 000 فرنك بالخطأ، أرجع المبلغ إلى +253 99 70 81 92 فورا", "is_scam": 1, "lang": "ar"},
    {"text": "D-Cash: You received 80 000 DJF. Click dcash-release.example to unlock the funds before midnight.", "is_scam": 1, "lang": "en"},
]
