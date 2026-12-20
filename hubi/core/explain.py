"""Template-based explanations in French, Somali, Arabic and English.

Rule: Hubi NEVER says a message is "safe". The best outcome is
"no scam signal detected, stay careful" (see ``FORBIDDEN_SAFE_WORDS``).

Somali strings were written by a non-native author: needs_native_review.
"""
from __future__ import annotations

import re

LANGS = ("fr", "so", "ar", "en")

LEVEL_LABEL = {
    "high": {"fr": "🔴 RISQUE ÉLEVÉ", "so": "🔴 KHATAR SARE", "ar": "🔴 خطر مرتفع", "en": "🔴 HIGH RISK"},
    "medium": {"fr": "🟠 RISQUE MOYEN", "so": "🟠 KHATAR DHEXE", "ar": "🟠 خطر متوسط", "en": "🟠 MEDIUM RISK"},
    "low": {"fr": "🟢 RISQUE FAIBLE", "so": "🟢 KHATAR YAR", "ar": "🟢 خطر منخفض", "en": "🟢 LOW RISK"},
}

LEVEL_SUMMARY = {
    "high": {
        "fr": "Ce message présente des signes forts d'arnaque.",
        "so": "Fariintan waxay leedahay calaamado xooggan oo khiyaano ah.",
        "ar": "هذه الرسالة تحمل علامات قوية على الاحتيال.",
        "en": "This message shows strong signs of a scam.",
    },
    "medium": {
        "fr": "Ce message présente des signes suspects. Méfiez-vous.",
        "so": "Fariintan waxay leedahay calaamado shaki leh. Iska jir.",
        "ar": "هذه الرسالة تحمل علامات مشبوهة. كن حذرا.",
        "en": "This message shows suspicious signs. Be careful.",
    },
    "low": {
        "fr": "Aucun signal d'arnaque détecté, restez prudent.",
        "so": "Lama helin calaamad khiyaano, hase yeeshee taxaddar.",
        "ar": "لم نرصد أي مؤشر احتيال، لكن ابقَ حذرا.",
        "en": "No scam signal detected, stay careful.",
    },
}

CATEGORY_NAME = {
    "mobile_money_fraud": {"fr": "fraude au paiement mobile", "so": "khiyaano lacagta moobilka",
                           "ar": "احتيال الدفع عبر الهاتف", "en": "mobile money fraud"},
    "fake_prize": {"fr": "faux gain / loterie", "so": "abaalmarin been ah", "ar": "جائزة وهمية / يانصيب",
                   "en": "fake prize / lottery"},
    "fake_job": {"fr": "fausse offre d'emploi", "so": "shaqo been ah", "ar": "عرض عمل وهمي", "en": "fake job offer"},
    "impersonation": {"fr": "usurpation d'institution ou d'entreprise", "so": "isku ekaysiin hay'ad ama shirkad",
                      "ar": "انتحال صفة مؤسسة أو شركة", "en": "impersonation of an institution or company"},
    "pin_otp_theft": {"fr": "vol de code PIN / OTP", "so": "xatooyo koodhka PIN / OTP",
                      "ar": "سرقة الرقم السري / رمز التحقق", "en": "PIN / OTP theft"},
    "fake_delivery": {"fr": "faux colis / douane", "so": "xirmo been ah / kastam", "ar": "طرد أو جمارك وهمية",
                      "en": "fake parcel / customs"},
    "fake_charity": {"fr": "fausse aide ou faux don", "so": "gargaar ama deeq been ah",
                     "ar": "مساعدة أو تبرع وهمي", "en": "fake aid or donation"},
}

HEADINGS = {
    "type": {"fr": "Type probable", "so": "Nooca suurtagalka ah", "ar": "النوع المحتمل", "en": "Likely type"},
    "why": {"fr": "Pourquoi", "so": "Sababta", "ar": "لماذا", "en": "Why"},
    "todo": {"fr": "À faire", "so": "Waxa la sameeyo", "ar": "ماذا تفعل", "en": "What to do"},
}

REASONS = {
    "credential_request": {
        "fr": "Le message vous demande un code secret (PIN/OTP). Aucun service légitime ne le demande.",
        "so": "Fariintu waxay kaa codsanaysaa koodh sir ah (PIN/OTP). Adeeg dhab ah weligii ma weydiisto.",
        "ar": "الرسالة تطلب منك رمزا سريا (PIN/OTP). لا توجد جهة موثوقة تطلبه.",
        "en": "The message asks for a secret code (PIN/OTP). No genuine service asks for it.",
    },
    "brand_lookalike": {
        "fr": "Le lien « {domain} » imite le nom d'une marque mais n'est pas son site officiel.",
        "so": "Linkiga « {domain} » wuxuu isku ekaysiinayaa magac shirkad, laakiin maaha boggeeda rasmiga ah.",
        "ar": "الرابط « {domain} » يقلد اسم علامة معروفة لكنه ليس موقعها الرسمي.",
        "en": "The link “{domain}” imitates a brand name but is not its official site.",
    },
    "url_shortener": {
        "fr": "Lien raccourci ({domain}) : la vraie destination est cachée.",
        "so": "Link la gaabiyay ({domain}): meesha dhabta ah ee uu kuu geynayo waa qarsoon tahay.",
        "ar": "رابط مختصر ({domain}): الوجهة الحقيقية مخفية.",
        "en": "Shortened link ({domain}): the real destination is hidden.",
    },
    "suspicious_tld": {
        "fr": "Adresse de site inhabituelle ({domain}).",
        "so": "Cinwaan bog aan caadi ahayn ({domain}).",
        "ar": "عنوان موقع غير معتاد ({domain}).",
        "en": "Unusual website address ({domain}).",
    },
    "ip_or_punycode_url": {
        "fr": "Lien trompeur (adresse IP ou caractères déguisés).",
        "so": "Link khiyaano ah (cinwaan IP ama xarfo la qariyay).",
        "ar": "رابط مضلل (عنوان IP أو حروف مموهة).",
        "en": "Misleading link (IP address or disguised characters).",
    },
    "obfuscation": {
        "fr": "Le texte est déguisé (lettres espacées, caractères cachés) pour tromper les filtres.",
        "so": "Qoraalka waa la qariyay (xarfo kala fog, calaamado qarsoon) si looga gudbo shaandhooyinka.",
        "ar": "النص مموه (حروف متباعدة أو رموز مخفية) لخداع أنظمة الحماية.",
        "en": "The text is disguised (spaced letters, hidden characters) to fool filters.",
    },
    "prize": {
        "fr": "Promesse de gain ou de cadeau inattendu.",
        "so": "Ballan abaalmarin ama hadiyad aan la filayn.",
        "ar": "وعد بجائزة أو هدية غير متوقعة.",
        "en": "Promise of an unexpected prize or gift.",
    },
    "release_fee": {
        "fr": "On vous annonce de l'argent puis on exige des frais pour le « débloquer » : un vrai virement ne demande jamais cela.",
        "so": "Lacag ayaa laguu sheegay, kadibna khidmad ayaa lagaa rabaa si loo furo: lacag dhab ah weligeed sidaas ma codsato.",
        "ar": "يُعلن لك عن مبلغ ثم يُطلب منك دفع رسوم «لتحريره»: التحويل الحقيقي لا يطلب ذلك أبدا.",
        "en": "You are told about money, then asked to pay a fee to \"release\" it: a real transfer never asks for that.",
    },
    "advance_fee": {
        "fr": "On vous demande de payer des frais avant de recevoir quelque chose.",
        "so": "Waxaa lagaa codsanayaa inaad lacag bixiso ka hor intaadan wax helin.",
        "ar": "يطلب منك دفع رسوم قبل استلام أي شيء.",
        "en": "You are asked to pay a fee before receiving anything.",
    },
    "mobile_money_error": {
        "fr": "Scénario classique du « transfert par erreur » : vérifiez votre solde vous-même avant de renvoyer quoi que ce soit.",
        "so": "Sheeko caan ah oo ah « lacag si qalad ah loo diray »: adigu hubi haraagaaga ka hor intaadan waxba dib u dirin.",
        "ar": "سيناريو معروف « تحويل بالخطأ »: تحقق من رصيدك بنفسك قبل إرجاع أي مبلغ.",
        "en": "Classic “sent by mistake” scenario: check your balance yourself before sending anything back.",
    },
    "institution_threat": {
        "fr": "Une institution vous menace de sanction par message : les administrations ne procèdent pas ainsi.",
        "so": "Hay'ad ayaa fariin kugu hanjabaysa ciqaab: xafiisyada dowladdu sidan uma shaqeeyaan.",
        "ar": "جهة رسمية تهددك بعقوبة عبر رسالة: الإدارات لا تعمل بهذه الطريقة.",
        "en": "An institution threatens you with a penalty by message: administrations do not work this way.",
    },
    "account_threat": {
        "fr": "Menace de blocage de votre compte ou de votre ligne.",
        "so": "Hanjabaad ah in akoonkaaga ama khadkaaga la xirayo.",
        "ar": "تهديد بإيقاف حسابك أو خطك.",
        "en": "Threat to block your account or line.",
    },
    "urgency": {
        "fr": "Ton urgent ou délai très court (« {ev} ») pour vous faire agir sans réfléchir.",
        "so": "Degdeg ama waqti gaaban (« {ev} ») si aad u samayso adigoon ka fikirin.",
        "ar": "استعجال أو مهلة قصيرة (« {ev} ») لدفعك إلى التصرف دون تفكير.",
        "en": "Urgency or very short deadline (“{ev}”) to push you to act without thinking.",
    },
    "foreign_phone": {
        "fr": "Numéro de téléphone étranger ou inhabituel.",
        "so": "Lambar taleefan shisheeye ama aan caadi ahayn.",
        "ar": "رقم هاتف أجنبي أو غير معتاد.",
        "en": "Foreign or unusual phone number.",
    },
    "job_offer": {
        "fr": "Offre d'emploi trop belle ou qui exige de payer.",
        "so": "Shaqo aad u qurux badan ama lacag lagaa rabo.",
        "ar": "عرض عمل مغر جدا أو يتطلب الدفع.",
        "en": "Job offer that is too good or requires payment.",
    },
    "delivery": {
        "fr": "Colis inattendu ou frais de livraison réclamés par message.",
        "so": "Xirmo aan la filayn ama kharash gaarsiin oo fariin lagu weydiinayo.",
        "ar": "طرد غير متوقع أو رسوم توصيل مطلوبة عبر رسالة.",
        "en": "Unexpected parcel or delivery fee requested by message.",
    },
    "charity": {
        "fr": "Aide ou don sollicité par message, hors canal officiel.",
        "so": "Gargaar ama deeq fariin lagu codsanayo, aan ahayn waddo rasmi ah.",
        "ar": "مساعدة أو تبرع مطلوب عبر رسالة خارج القنوات الرسمية.",
        "en": "Aid or donation requested by message, outside official channels.",
    },
    "click_request": {
        "fr": "On vous pousse à cliquer sur un lien.",
        "so": "Waxaa lagugu cadaadinayaa inaad link riixdo.",
        "ar": "يتم دفعك للضغط على رابط.",
        "en": "You are pushed to click a link.",
    },
    "has_url": {
        "fr": "Le message contient un lien ({domain}) : ne l'ouvrez pas sans vérifier.",
        "so": "Fariintu waxay leedahay link ({domain}): ha furin adigoon hubin.",
        "ar": "الرسالة تحتوي على رابط ({domain}): لا تفتحه قبل التحقق.",
        "en": "The message contains a link ({domain}): don't open it without checking.",
    },
    "phone_number": {
        "fr": "Le message vous renvoie vers un numéro de téléphone inconnu.",
        "so": "Fariintu waxay kuu tilmaamaysaa lambar taleefan aan la aqoon.",
        "ar": "الرسالة تحيلك إلى رقم هاتف غير معروف.",
        "en": "The message points you to an unknown phone number.",
    },
    "ml_pattern": {
        "fr": "Le style du message ressemble à des arnaques connues ({category}).",
        "so": "Qaabka fariintu wuxuu u eg yahay khiyaanooyin la yaqaan ({category}).",
        "ar": "أسلوب الرسالة يشبه عمليات احتيال معروفة ({category}).",
        "en": "The message style resembles known scams ({category}).",
    },
    # reasons for low risk
    "protective_notice": {
        "fr": "Le message rappelle de ne jamais partager votre code : c'est le comportement d'un vrai service.",
        "so": "Fariintu waxay ku xasuusinaysaa inaadan koodhka la wadaagin: taasi waa dhaqanka adeeg dhab ah.",
        "ar": "الرسالة تذكرك بعدم مشاركة الرمز: هذا سلوك جهة حقيقية.",
        "en": "The message reminds you never to share your code: that is how a genuine service behaves.",
    },
    "transaction_notice": {
        "fr": "Le message a la forme d'une notification de transaction, sans lien ni demande. Vérifiez quand même le montant dans votre application.",
        "so": "Fariintu waxay u egtahay ogeysiis lacageed oo caadi ah, link iyo codsi la'aan. Hase yeeshee lacagta ku hubi app-kaaga.",
        "ar": "الرسالة تشبه إشعار معاملة عاديا، دون رابط أو طلب. تحقق مع ذلك من المبلغ في تطبيقك.",
        "en": "The message looks like a normal transaction notice, with no link or request. Still check the amount in your app.",
    },
    "no_link": {
        "fr": "Aucun lien suspect détecté.",
        "so": "Lama helin link shaki leh.",
        "ar": "لم يتم العثور على رابط مشبوه.",
        "en": "No suspicious link detected.",
    },
    "no_request": {
        "fr": "Aucune demande de code secret ni de paiement détectée.",
        "so": "Lama helin codsi koodh sir ah ama lacag bixin.",
        "ar": "لا يوجد طلب لرمز سري أو دفع.",
        "en": "No request for a secret code or payment detected.",
    },
    "no_pressure": {
        "fr": "Pas de menace ni d'urgence artificielle.",
        "so": "Ma jiro hanjabaad ama degdeg been ah.",
        "ar": "لا يوجد تهديد أو استعجال مصطنع.",
        "en": "No threat or artificial urgency.",
    },
}

# Order = priority when choosing the 2-4 reasons shown.
REASON_PRIORITY = [
    "credential_request", "release_fee", "brand_lookalike", "mobile_money_error", "advance_fee", "institution_threat",
    "obfuscation", "url_shortener", "ip_or_punycode_url", "account_threat", "prize", "urgency",
    "suspicious_tld", "job_offer", "delivery", "charity", "foreign_phone", "click_request", "has_url",
    "phone_number",
]

ACTIONS = {
    "pin_otp_theft": {
        "fr": "Ne partagez jamais votre code PIN ou OTP, même avec un « agent ». Supprimez le message.",
        "so": "Weligaa ha la wadaagin PIN-kaaga ama OTP-gaaga, xitaa « shaqaale ». Tirtir fariinta.",
        "ar": "لا تشارك أبدا رقمك السري أو رمز التحقق، حتى مع « موظف ». احذف الرسالة.",
        "en": "Never share your PIN or OTP, even with an “agent”. Delete the message.",
    },
    "mobile_money_fraud": {
        "fr": "Ne renvoyez rien. Vérifiez votre solde dans l'application ou appelez directement votre opérateur.",
        "so": "Waxba dib ha u dirin. Ku hubi haraagaaga app-ka ama si toos ah u wac shirkadda.",
        "ar": "لا ترجع أي مبلغ. تحقق من رصيدك في التطبيق أو اتصل مباشرة بمشغلك.",
        "en": "Don't send anything back. Check your balance in the app or call your operator directly.",
    },
    "fake_prize": {
        "fr": "Ne payez aucun frais : un vrai gain ne coûte rien. Ne cliquez pas.",
        "so": "Ha bixin wax khidmad ah: abaalmarin dhab ah lacag kuma baxdo. Ha riixin.",
        "ar": "لا تدفع أي رسوم: الجائزة الحقيقية لا تكلف شيئا. لا تضغط على الرابط.",
        "en": "Don't pay any fee: a real prize costs nothing. Don't click.",
    },
    "fake_job": {
        "fr": "Ne payez jamais pour obtenir un emploi. Vérifiez l'employeur par un canal officiel.",
        "so": "Weligaa lacag ha bixin si aad shaqo u hesho. Shirkadda ku hubi waddo rasmi ah.",
        "ar": "لا تدفع أبدا للحصول على وظيفة. تحقق من صاحب العمل عبر قناة رسمية.",
        "en": "Never pay to get a job. Check the employer through an official channel.",
    },
    "impersonation": {
        "fr": "Ne cliquez pas. Contactez l'institution par son numéro ou son guichet officiel.",
        "so": "Ha riixin. La xiriir hay'adda lambarkeeda ama xafiiskeeda rasmiga ah.",
        "ar": "لا تضغط على الرابط. اتصل بالمؤسسة عبر رقمها أو مكتبها الرسمي.",
        "en": "Don't click. Contact the institution via its official number or office.",
    },
    "fake_delivery": {
        "fr": "Ne payez pas par lien. Renseignez-vous directement au bureau de poste.",
        "so": "Ha ku bixin link. Si toos ah u weydii xafiiska boostada.",
        "ar": "لا تدفع عبر الرابط. استفسر مباشرة في مكتب البريد.",
        "en": "Don't pay via a link. Ask directly at the post office.",
    },
    "fake_charity": {
        "fr": "Ne donnez ni code ni frais. Les aides officielles passent par les guichets publics.",
        "so": "Ha bixin koodh ama khidmad. Gargaarka rasmiga ah wuxuu maraa xafiisyada dowladda.",
        "ar": "لا تعط أي رمز أو رسوم. المساعدات الرسمية تمر عبر الشبابيك الحكومية.",
        "en": "Give neither code nor fee. Official aid goes through public offices.",
    },
    "low": {
        "fr": "En cas de doute, vérifiez auprès de l'expéditeur par un autre moyen (appel direct). Ne partagez jamais votre code PIN.",
        "so": "Haddii aad shaki qabto, ku hubi qofka soo diray si kale (wac si toos ah). Weligaa ha la wadaagin PIN-kaaga.",
        "ar": "إذا كان لديك شك، تحقق من المرسل بطريقة أخرى (اتصال مباشر). لا تشارك رقمك السري أبدا.",
        "en": "If in doubt, check with the sender another way (direct call). Never share your PIN.",
    },
}

FOOTER = {
    "fr": "ℹ️ Hubi est un outil d'aide : il peut se tromper.",
    "so": "ℹ️ Hubi waa qalab caawin ah: wuu khaldami karaa.",
    "ar": "ℹ️ هوبي أداة مساعدة وقد يخطئ.",
    "en": "ℹ️ Hubi is a helper tool and can be wrong.",
}

SYSTEM_MESSAGES = {
    "welcome": {
        "fr": "Bonjour, je suis Hubi 🛡️. Envoyez-moi un SMS, un lien, une capture d'écran ou une note vocale suspects : je vous dis s'il y a des signes d'arnaque.",
        "so": "Salaan, waxaan ahay Hubi 🛡️. Ii soo dir SMS, link, sawir shaashad ama fariin cod ah oo aad ka shakisan tahay: waxaan kuu sheegayaa haddii ay jiraan calaamado khiyaano.",
        "ar": "مرحبا، أنا هوبي 🛡️. أرسل لي رسالة أو رابطا أو لقطة شاشة أو رسالة صوتية مشبوهة، وسأخبرك إن كانت فيها علامات احتيال.",
        "en": "Hello, I am Hubi 🛡️. Send me a suspicious SMS, link, screenshot or voice note and I will tell you if it shows signs of a scam.",
    },
    "empty": {
        "fr": "Je n'ai reçu aucun texte. Envoyez-moi le message suspect (texte, lien, capture ou note vocale).",
        "so": "Wax qoraal ah ma helin. Ii soo dir fariinta shakiga leh (qoraal, link, sawir ama cod).",
        "ar": "لم أستلم أي نص. أرسل لي الرسالة المشبوهة (نص أو رابط أو صورة أو تسجيل صوتي).",
        "en": "I received no text. Send me the suspicious message (text, link, screenshot or voice note).",
    },
    "ocr_unavailable": {
        "fr": "Je ne peux pas lire les images sur ce serveur (OCR non installé). Copiez-collez le texte du message, s'il vous plaît.",
        "so": "Server-kan sawirro ma akhrin karo (OCR lama rakibin). Fadlan koobiyee oo ii soo dheji qoraalka fariinta.",
        "ar": "لا يمكنني قراءة الصور على هذا الخادم (OCR غير مثبت). من فضلك انسخ نص الرسالة والصقه.",
        "en": "I can't read images on this server (OCR not installed). Please copy and paste the message text.",
    },
    "ocr_empty": {
        "fr": "Je n'ai trouvé aucun texte lisible dans l'image. Essayez une capture plus nette ou copiez le texte.",
        "so": "Sawirka kuma helin qoraal la akhrin karo. Isku day sawir ka cad ama koobiyee qoraalka.",
        "ar": "لم أجد نصا مقروءا في الصورة. جرب لقطة أوضح أو انسخ النص.",
        "en": "I found no readable text in the image. Try a sharper screenshot or copy the text.",
    },
    "asr_unavailable": {
        "fr": "Je ne peux pas encore écouter les notes vocales ici. Écrivez-moi ce que dit le message ou envoyez une capture d'écran.",
        "so": "Weli halkan kama dhegaysan karo fariimaha codka. Ii qor waxa fariintu sheegayso ama soo dir sawir shaashad.",
        "ar": "لا يمكنني الاستماع إلى الرسائل الصوتية هنا بعد. اكتب لي ما تقوله الرسالة أو أرسل لقطة شاشة.",
        "en": "I can't listen to voice notes here yet. Write down what the message says or send a screenshot.",
    },
    "asr_failed": {
        "fr": "Je n'ai pas bien compris la note vocale (la reconnaissance du somali est encore faible). Pouvez-vous écrire le message ?",
        "so": "Si fiican uma fahmin fariinta codka (aqoonsiga codka Soomaaliga weli waa daciif). Ma qori kartaa fariinta?",
        "ar": "لم أفهم الرسالة الصوتية جيدا (التعرف على الصوت ما زال ضعيفا). هل يمكنك كتابة الرسالة؟",
        "en": "I could not understand the voice note well (speech recognition is still weak, especially for Somali). Can you type the message?",
    },
    "transcript": {
        "fr": "📝 Texte compris : « {text} »",
        "so": "📝 Qoraalka la fahmay: « {text} »",
        "ar": "📝 النص المفهوم: « {text} »",
        "en": "📝 Text understood: “{text}”",
    },
}

# Words that would claim a message is safe. Checked by tests and by the LLM guard.
FORBIDDEN_SAFE_WORDS = {
    "fr": [r"\bsûre?s?\b", r"sans risque", r"sans danger", r"aucun risque", r"en toute sécurité"],
    "so": [r"\bammaan\b", r"khatar ma leh", r"wax khatar ah ma"],
    "ar": [r"آمن", r"لا خطر", r"بدون خطر", r"لا يوجد خطر"],
    "en": [r"\bsafe\b", r"no risk", r"risk-free", r"\blegit(imate)?\b", r"100 ?%"],
}


def contains_safe_claim(text: str, lang: str | None = None) -> bool:
    langs = [lang] if lang in FORBIDDEN_SAFE_WORDS else list(FORBIDDEN_SAFE_WORDS)
    low = text.lower()
    return any(re.search(p, low) for l in langs for p in FORBIDDEN_SAFE_WORDS[l])


def system_message(key: str, lang: str, **kw) -> str:
    lang = lang if lang in LANGS else "fr"
    return SYSTEM_MESSAGES[key][lang].format(**kw)


def multilingual(key: str, langs=("so", "ar", "fr")) -> str:
    """Same system message in several languages (used when the language is unknown)."""
    return "\n\n".join(SYSTEM_MESSAGES[key][l] for l in langs)


def choose_reasons(level: str, category: str, active: list[str], evidence: dict, domain: str | None,
                   ml_used: bool, lang: str) -> list[str]:
    keys: list[str] = []
    if level != "low":
        keys = [k for k in REASON_PRIORITY if k in active]
        # avoid redundant link reasons
        if any(k in keys for k in ("brand_lookalike", "url_shortener", "suspicious_tld", "ip_or_punycode_url")):
            keys = [k for k in keys if k != "has_url"]
        if "credential_request" in keys or "mobile_money_error" in keys:
            keys = [k for k in keys if k != "phone_number"]
        if "foreign_phone" in keys:
            keys = [k for k in keys if k != "phone_number"]
        keys = keys[:3]
        if ml_used and len(keys) < 4:
            keys.append("ml_pattern")
        if len(keys) < 2:
            keys.append("phone_number" if "phone_number" in active and "phone_number" not in keys else "ml_pattern")
            keys = list(dict.fromkeys(keys))
            if len(keys) < 2:
                keys.append("no_pressure" if "urgency" not in active else "urgency")
    else:
        if "protective_notice" in active:
            keys.append("protective_notice")
        if "transaction_notice" in active:
            keys.append("transaction_notice")
        if not any(k in active for k in ("url_shortener", "suspicious_tld", "brand_lookalike", "ip_or_punycode_url")):
            keys.append("no_link")
        if "credential_request" not in active and "advance_fee" not in active:
            keys.append("no_request")
        if "urgency" not in active and "account_threat" not in active:
            keys.append("no_pressure")
        if len(keys) < 2:
            keys.append("has_url" if "has_url" in active else "phone_number" if "phone_number" in active else "no_pressure")
        keys = list(dict.fromkeys(keys))[:4]

    cat_name = CATEGORY_NAME.get(category, {}).get(lang, category)
    out = []
    for k in keys[:4]:
        ev = ", ".join(evidence.get(k, [])[:2]) or "…"
        out.append(REASONS[k][lang].format(domain=domain or ev, ev=ev, category=cat_name))
    return out


def render(level: str, category: str, reasons: list[str], lang: str, transcript: str | None = None) -> str:
    lang = lang if lang in LANGS else "fr"
    lines = []
    if transcript:
        lines.append(system_message("transcript", lang, text=transcript[:300]))
        lines.append("")
    lines.append(f"{LEVEL_LABEL[level][lang]}")
    lines.append(LEVEL_SUMMARY[level][lang])
    if level != "low" and category in CATEGORY_NAME:
        lines.append(f"{HEADINGS['type'][lang]} : {CATEGORY_NAME[category][lang]}" if lang == "fr"
                     else f"{HEADINGS['type'][lang]}: {CATEGORY_NAME[category][lang]}")
    lines.append("")
    lines.append(f"{HEADINGS['why'][lang]}{' :' if lang == 'fr' else ':'}")
    lines.extend(f"• {r}" for r in reasons)
    lines.append("")
    action = ACTIONS["low"][lang] if level == "low" else ACTIONS.get(category, ACTIONS["impersonation"])[lang]
    lines.append(f"{HEADINGS['todo'][lang]}{' :' if lang == 'fr' else ':'} {action}")
    lines.append("")
    lines.append(FOOTER[lang])
    return "\n".join(lines)
