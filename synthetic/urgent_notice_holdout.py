"""SYNTHETIC hold-out set: transaction notices carrying an urgency word (never used for training).

Written BEFORE the "urgency alone does not block a transaction notice" change:
* legit: genuine-looking notices with an urgency word or label ("Urgent:",
  "Degdeg:", "عاجل", "now"/"hadda" used as "current balance") but NO request;
* scam: forged notices where the urgency comes with a request (send back, code,
  link, call, fee) - these must stay flagged.
Somali lines: needs_native_review. Fictitious brands, numbers and domains only.
"""

URGENT_NOTICE_HOLDOUT = [
    # ---------------------------------------------------------------- legit
    {"text": "Degdeg: D-Cash: Waxaad heshay 7 500 FDJ +253 99 14 22 63. Haraaga cusub 19 000 FDJ.", "is_scam": 0, "lang": "so"},
    {"text": "SahalPay: Waxaad u dirtay 2 000 FDJ. Haraagaagu hadda waa 6 300 FDJ. Tix TX11842.", "is_scam": 0, "lang": "so"},
    {"text": "Urgent: D-Cash: lacag 12 000 FDJ ah ayaa lagu soo shubay akoonkaaga. Haraaga cusub 15 500 FDJ.", "is_scam": 0, "lang": "so"},
    {"text": "D-Cash: Waxaad la baxday 3 000 FDJ isla markaaba wakiilka 5512. Haraaga cusub 900 FDJ.", "is_scam": 0, "lang": "so"},
    {"text": "Urgent : SahalPay : vous avez reçu 9 000 FDJ du +253 99 30 41 77. Nouveau solde : 13 400 FDJ.", "is_scam": 0, "lang": "fr"},
    {"text": "D-Cash : dépôt de 5 000 FDJ effectué immédiatement. Solde disponible : 8 250 FDJ.", "is_scam": 0, "lang": "fr"},
    {"text": "عاجل: D-Cash: استلمت 6 000 فرنك من +253 99 51 72 30. الرصيد الجديد 10 200 فرنك.", "is_scam": 0, "lang": "ar"},
    {"text": "URGENT: SahalPay: You received 4 500 DJF from +253 99 47 18 26. New balance: 7 700 DJF.", "is_scam": 0, "lang": "en"},
    # ---------------------------------------------------------------- scams: urgency + a request
    {"text": "Degdeg: Waxaad heshay 60 000 FDJ si qalad ah. Dib ii soo celi +253 99 82 40 15 hadda.", "is_scam": 1, "lang": "so"},
    {"text": "Urgent: D-Cash: Waxaad heshay 25 000 FDJ. Noo soo dir koodhka aad heshay si lacagta loo xaqiijiyo.", "is_scam": 1, "lang": "so"},
    {"text": "SahalPay: Haraaga cusub 90 000 FDJ. Isla markaaba riix sahal-unlock.test si aanu akoonkaaga loo xirin.", "is_scam": 1, "lang": "so"},
    {"text": "Urgent : vous avez reçu 40 000 FDJ. Appelez vite le +999 41 300 2211 pour confirmer, sinon le montant sera annulé.", "is_scam": 1, "lang": "fr"},
    {"text": "عاجل: استلمت 70 000 فرنك. ادفع 2 000 فرنك رسوم فورا لتحرير المبلغ.", "is_scam": 1, "lang": "ar"},
    {"text": "URGENT: You received 55 000 DJF by mistake. Send it back now to +253 99 93 12 08.", "is_scam": 1, "lang": "en"},
]
