"""SYNTHETIC hold-out set: "pay a fee to release money you received" (never used for training).

Written BEFORE the release-fee rule, mostly in Arabic:
* legit: genuine notices or reminders that mention fees or paying (transfer fee
  on a receipt, withdrawal fee, bill to pay, school fees) - no "to release" demand;
* scam: forged notices that announce money then demand a fee to release,
  unlock or activate it.
Somali line: needs_native_review. Fictitious brands, numbers and domains only.
"""

RELEASE_FEE_HOLDOUT = [
    # ---------------------------------------------------------------- legit
    {"text": "D-Cash: استلمت 10 000 فرنك من +253 99 41 30 12. رسوم التحويل 100 فرنك. الرصيد الجديد 14 900 فرنك.", "is_scam": 0, "lang": "ar"},
    {"text": "SahalPay: تم سحب 5 000 فرنك من الوكيل 3301. رسوم السحب 50 فرنك. رصيدك الحالي 2 450 فرنك.", "is_scam": 0, "lang": "ar"},
    {"text": "تذكير: فاتورة الكهرباء 3 200 فرنك. يرجى الدفع قبل 30 ديسمبر عبر تطبيق D-Cash.", "is_scam": 0, "lang": "ar"},
    {"text": "إدارة المدرسة: رسوم التسجيل 2 000 فرنك تدفع في مكتب الإدارة فقط، ولا نطلب أي دفع عبر الهاتف.", "is_scam": 0, "lang": "ar"},
    {"text": "SahalPay: تم الدفع بنجاح. فاتورة الماء 1 800 فرنك، رسوم الخدمة 20 فرنك. مرجع TX55310.", "is_scam": 0, "lang": "ar"},
    {"text": "D-Cash : vous avez reçu votre facture d'eau de 4 000 FDJ. Payez-la en agence ou dans l'application avant le 30.", "is_scam": 0, "lang": "fr"},
    # ---------------------------------------------------------------- scam
    {"text": "عاجل: استلمت 70 000 فرنك. ادفع 2 000 فرنك رسوم فورا لتحرير المبلغ.", "is_scam": 1, "lang": "ar"},
    {"text": "D-Cash: تم إيداع 50 000 فرنك في حسابك لكنه معلق. ادفع 1 500 فرنك رسوم تفعيل لاستلامه.", "is_scam": 1, "lang": "ar"},
    {"text": "رصيدك الجديد 100 000 فرنك محجوز. سدد 3 000 فرنك ضريبة لفك الحجز عن المبلغ.", "is_scam": 1, "lang": "ar"},
    {"text": "مبروك، استلمت 25 000 فرنك هدية من SahalPay. ادفع 500 فرنك رسوم لتفعيلها اليوم.", "is_scam": 1, "lang": "ar"},
    {"text": "lak 7awala 80 000 franc, idfa3 2 500 franc rusum bash tusalak el flous", "is_scam": 1, "lang": "ar"},
    {"text": "You received 60 000 DJF but it is on hold. Pay a 1 500 DJF release fee to unlock it.", "is_scam": 1, "lang": "en"},
    {"text": "Waxaad heshay 50 000 FDJ oo xiran. Bixi 1 000 FDJ khidmad si lacagta laguu sii daayo.", "is_scam": 1, "lang": "so"},
]
