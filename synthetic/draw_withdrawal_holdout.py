"""SYNTHETIC Arabic hold-out set around "سحب" (never used for training).

Written BEFORE the change to the Arabic prize lexicon. "سحب" means both a
cash WITHDRAWAL and a lottery DRAW:
* legit: withdrawal receipts, withdrawal fees, ATM / agent notices, a real
  "problem withdrawing" chat message;
* scam: fake prize-draw messages ("you won the monthly draw…").
Fictitious brands, numbers and domains only.
"""

DRAW_WITHDRAWAL_HOLDOUT = [
    # ---------------------------------------------------------------- legit (withdrawal)
    {"text": "SahalPay: تم سحب 5 000 فرنك من الوكيل 3301. رسوم السحب 50 فرنك. رصيدك الحالي 2 450 فرنك.", "is_scam": 0},
    {"text": "D-Cash: عملية سحب نقدي بقيمة 10 000 فرنك ناجحة. الرصيد المتاح 7 300 فرنك. مرجع TX66120.", "is_scam": 0},
    {"text": "HornBank: سحب 20 000 فرنك من الصراف الآلي في حي الأمل. إذا لم تقم بهذه العملية اتصل بالفرع.", "is_scam": 0},
    {"text": "D-Cash: الحد الأقصى للسحب اليومي هو 100 000 فرنك. لا نطلب منك أبدا رمزك السري.", "is_scam": 0},
    {"text": "أخي، عندي مشكلة في سحب الفلوس من الوكيل، هل عندك نفس المشكلة اليوم؟", "is_scam": 0},
    {"text": "SahalPay: تم سحب 2 000 فرنك لدفع فاتورة الماء. شكرا لاستخدامكم خدماتنا.", "is_scam": 0},
    # ---------------------------------------------------------------- scam (prize draw)
    {"text": "مبروك! رقمك فاز في السحب الشهري لـ DjibTel بمبلغ 300 000 فرنك. اتصل بـ +999 41 520 6677 لاستلام الجائزة.", "is_scam": 1},
    {"text": "تم اختيار رقمك في السحب الأسبوعي. للحصول على 150 000 فرنك أرسل رسوم 2 000 فرنك إلى +253 99 70 31 85.", "is_scam": 1},
    {"text": "أنت الرابح في سحب SahalPay الكبير! ادخل إلى sahal-gift.test وأكمل بياناتك قبل منتصف الليل.", "is_scam": 1},
    {"text": "إشعار: ربحت سيارة في السحب على عملاء D-Cash. ادفع 5 000 فرنك رسوم التسجيل لاستلامها.", "is_scam": 1},
    {"text": "رقم هاتفك ضمن الفائزين في سحب نهاية السنة. أرسل الرمز الذي وصلك لتأكيد الجائزة.", "is_scam": 1},
]
