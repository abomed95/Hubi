"""Lexicons used by language identification and feature extraction.

All entries are matched on the *skeleton* form produced by
``hubi.core.normalize`` (lower-case, accents stripped for Latin script,
Arabic letters unified). Keep entries in that form.

Somali entries were written by a non-native author: needs_native_review.
"""

# --- Language identification -------------------------------------------------
# Frequent function words / very common words per language (skeleton form).
LANG_KEYWORDS = {
    "fr": {
        "le", "la", "les", "de", "des", "du", "un", "une", "et", "est", "vous", "votre",
        "vos", "pour", "sur", "dans", "avec", "pas", "ne", "que", "qui", "nous", "je",
        "tu", "il", "au", "aux", "ce", "cette", "mon", "ma", "mes", "ton", "ta", "sont",
        "avez", "etes", "merci", "bonjour", "salut", "compte", "code", "envoyez", "cliquez",
        "demain", "ce soir", "maman", "frere", "aujourd'hui", "veuillez", "felicitations",
    },
    "so": {
        "waa", "waxaad", "waxaan", "iyo", "ka", "ku", "u", "ee", "oo", "ah", "aad", "la",
        "fadlan", "lacag", "lacagta", "akoonkaaga", "koodhka", "maanta", "berri", "hooyo",
        "walaal", "mahadsanid", "haa", "maya", "sidee", "tahay", "soo", "dir", "riix",
        "shaqo", "hambalyo", "kaalmo", "xirmo", "ayaa", "ayaad", "isla", "markaaba",
        "nabad", "salaan", "guuleysatay", "lambarka", "sirta", "ha", "wadaagin", "qof",
        "kasta", "si", "degdeg", "ahaan", "kuu", "ii", "noo", "aan", "ugu", "wuxuu",
        "waxay", "jiro", "imow", "caawa", "saacad", "galab", "subax", "magaalada",
    },
    "en": {
        "the", "you", "your", "is", "are", "to", "and", "of", "for", "on", "in", "with",
        "please", "click", "account", "has", "been", "have", "we", "our", "this", "now",
        "send", "won", "congratulations", "hi", "hello", "thanks", "will", "be", "it",
        "my", "me", "tomorrow", "today", "mum", "dad", "see", "at",
    },
    # Arabic written in Latin letters ("arabizi"), common in SMS.
    "ar_latn": {
        "salam", "salaam", "habibi", "wallah", "wallahi", "inshallah", "mabrouk", "mabruk",
        "ana", "inta", "enta", "inti", "3ndak", "3andak", "3andek", "ya", "akhi", "ukhti",
        "shukran", "law", "sar", "fi", "mish", "kifak", "kif", "keef", "7abibi", "el",
        "ilyom", "elyoum", "bukra", "ba3d", "rasel", "ersel", "ra9m", "raqm", "7sab",
        "hisab", "flous", "fulus", "jaiza", "ja2iza", "rbe7t", "rbiht", "dughri", "hala",
    },
}

# --- Feature lexicons (skeleton form) -----------------------------------------
URGENCY = {
    "fr": ["urgent", "immediatement", "tout de suite", "dans 24h", "dans 24 h", "dans 48h",
           "dernier delai", "avant minuit", "sous peine", "sinon votre", "derniere chance",
           "dernier avertissement", "expire aujourd'hui", "aujourd'hui seulement", "vite"],
    "so": ["degdeg", "isla markaaba", "maanta kaliya", "saacadaha soo socda", "24 saac",
           "48 saac", "haddii kale", "fursadda ugu dambeysa", "hadda"],
    "ar": ["عاجل", "فورا", "حالا", "خلال 24", "خلال 48", "اخر فرصه", "اخر موعد", "والا",
           "قبل منتصف الليل", "اليوم فقط"],
    "en": ["urgent", "immediately", "right now", "within 24", "within 48", "last chance",
           "final notice", "final warning", "expires today", "today only", "asap"],
}

CREDENTIAL = {
    "fr": ["code pin", "code secret", "mot de passe", "code de confirmation", "code de verification",
           "code recu", "code otp", "otp", "pin", "code de validation", "code d'acces", "code a 4",
           "code a 6", "identifiants"],
    "so": ["pin-ka", "pinka", "pin", "koodhka", "koodka", "lambarka sirta", "furaha sirta",
           "erayga sirta", "otp", "koodh"],
    "ar": ["الرقم السري", "رمز التحقق", "كلمه السر", "كلمه المرور", "الكود", "رمز", "otp",
           "pin", "الرمز"],
    "en": ["pin", "otp", "password", "verification code", "security code", "passcode",
           "one-time code", "login details"],
    "ar_latn": ["ra9m sirri", "raqm sirri", "el code", "pin", "otp", "kod"],
}

REQUEST_VERB = {
    "fr": ["envoyez", "envoie", "envoyer", "communiquez", "donnez", "donne", "partagez",
           "transmettez", "renvoyez", "repondez avec", "indiquez", "saisissez", "confirmez",
           "tapez", "composez"],
    "so": ["soo dir", "ii soo dir", "noo soo dir", "dir", "noo sheeg", "ii sheeg", "qor",
           "geli", "xaqiiji", "soo celi", "dib ii soo celi", "u dir"],
    "ar": ["ارسل", "ارسلي", "ابعث", "زودنا", "اعطني", "شارك", "ادخل", "اكتب", "اكد",
           "حول", "ارجع", "رد"],
    "en": ["send", "share", "give", "provide", "reply with", "enter", "confirm", "forward",
           "text back", "send back", "transfer"],
    "ar_latn": ["rasel", "ersel", "ab3at", "ib3at", "a3tini", "3tini", "rja3"],
}

# Phrases that *protect* the user ("never share this code") -> legit OTP notices.
PROTECTIVE = {
    "fr": ["ne le partagez", "ne partagez jamais", "ne communiquez jamais", "ne le communiquez",
           "ne le donnez", "personne ne vous demandera", "ne vous demandera jamais",
           "ne demandera jamais", "aucun agent ne", "ne transmettez jamais", "ne divulguez"],
    "so": ["ha la wadaagin", "ha u dirin", "cidna ha", "qofna ha", "weligaa ha", "marnaba ha",
           "ma weydiin doono"],
    "ar": ["لا تشارك", "لا تعط", "لا ترسل", "لن يطلب", "لا تخبر", "لا تفصح"],
    "en": ["do not share", "don't share", "never share", "never ask", "will never ask",
           "do not give", "don't give"],
}

PRIZE = {
    "fr": ["vous avez gagne", "tu as gagne", "gagnant", "loterie", "tirage au sort", "jackpot",
           "lot de", "recompense", "cadeau", "bonus exceptionnel", "selectionne", "heureux elu"],
    "so": ["ku guuleysatay", "ku guuleystay", "ku guulaysatay", "guuleyste", "guuleystay", "abaalmarin", "bakhtiyaanasiib", "hadiyad",
           "lagu doortay", "lottery", "jaa'isad"],
    "ar": ["ربحت", "فزت", "جائزه", "الفائز", "يانصيب", "هديه", "مكافاه", "تم اختيارك",
           # "سحب" alone also means a cash withdrawal ("تم سحب", "رسوم السحب"): only draw phrasings count
           "في سحب", "في السحب", "السحب الشهري", "السحب الاسبوعي", "السحب السنوي", "السحب على",
           "سحب الجوائز", "سحب اليانصيب"],
    "en": ["you have won", "you won", "winner", "lottery", "prize", "jackpot", "reward",
           "selected", "lucky draw", "gift card"],
    "ar_latn": ["rbe7t", "rbiht", "rbe7", "jaiza", "ja2iza", "mabrouk rbe7t", "fozt"],
}

FEE = {
    "fr": ["frais de", "frais d'", "payer", "payez", "reglez", "versez", "envoyez", "depot de",
           "caution", "frais de dossier", "frais de livraison", "frais de dedouanement", "taxe"],
    "so": ["khidmad", "lacag bixi", "bixi", "kharash", "canshuur", "dir lacag", "soo dir lacag",
           "lacagta diiwaangelinta", "ku shub"],
    "ar": ["رسوم", "ادفع", "دفع", "حول", "ضريبه", "تامين", "مبلغ"],
    "en": ["fee", "pay", "deposit", "processing charge", "customs charge", "send money",
           "transfer", "registration fee"],
}

JOB = {
    "fr": ["offre d'emploi", "recrutement", "recrute", "travail a domicile", "salaire", "poste de",
           "embauche", "emploi", "job", "contrat de travail", "visa de travail"],
    "so": ["shaqo", "mushahar", "shaqaale", "shaqaalaysiin", "fiisaha shaqada", "qandaraas"],
    "ar": ["وظيفه", "وظائف", "راتب", "توظيف", "عمل من المنزل", "تاشيره عمل", "فرصه عمل"],
    "en": ["job offer", "recruitment", "hiring", "work from home", "salary", "vacancy", "job",
           "work visa"],
}

INSTITUTION = {
    "fr": ["anc", "ministere", "police", "douane", "douanes", "banque centrale", "impots", "cnss",
           "gouvernement", "tribunal", "gendarmerie", "prefecture", "administration", "agence nationale"],
    "so": ["dowladda", "wasaaradda", "booliska", "kastamka", "bangiga dhexe", "maxkamadda",
           "hay'adda", "anc"],
    "ar": ["الوزاره", "وزاره", "الشرطه", "الجمارك", "البنك المركزي", "الحكومه", "المحكمه",
           "الضرائب", "الوكاله الوطنيه"],
    "en": ["ministry", "police", "customs", "central bank", "government", "court", "tax office",
           "national agency", "anc"],
}

THREAT = {
    "fr": ["amende", "poursuite", "poursuites", "bloque", "bloquee", "suspendu", "suspendue",
           "desactive", "ferme", "fermeture", "sanction", "arrestation", "convocation", "penalite"],
    "so": ["ganaax", "la xiray", "la xirayaa", "xiran", "la joojiyay", "la joojin doonaa",
           "xabsi", "ciqaab", "baaritaan"],
    "ar": ["غرامه", "ايقاف", "تعليق", "حظر", "اغلاق", "ملاحقه", "اعتقال", "عقوبه", "مخالفه"],
    "en": ["fine", "suspended", "blocked", "deactivated", "closed", "penalty", "arrest",
           "legal action", "locked"],
}

DELIVERY = {
    "fr": ["colis", "livraison", "livreur", "dedouanement", "expedition", "paquet", "suivi de"],
    "so": ["xirmo", "baqshad", "gaarsiin", "alaab", "boostada"],
    "ar": ["طرد", "شحنه", "توصيل", "الشحن", "البريد"],
    "en": ["parcel", "package", "delivery", "shipment", "courier", "tracking"],
}

CHARITY = {
    "fr": ["aide humanitaire", "aide sociale", "subvention", "don", "dons", "aide financiere",
           "programme d'aide", "allocation", "bourse", "solidarite", "secours"],
    "so": ["kaalmo", "gargaar", "deeq", "sadaqo", "kaalmada", "gargaarka"],
    "ar": ["مساعده", "مساعدات", "تبرع", "منحه", "دعم", "اعانه", "صدقه", "زكاه"],
    "en": ["aid", "donation", "grant", "relief", "assistance", "charity", "subsidy"],
}

# Mobile money "send it back" / transfer error scams.
MOBILE_MONEY = {
    "fr": ["erreur de transfert", "envoye par erreur", "par erreur", "renvoyez", "remboursez",
           "transfert", "solde", "porte-monnaie", "mobile money", "recharge"],
    "so": ["si qalad ah", "qalad", "dib ii soo celi", "soo celi", "xawaalad", "lacag dirid",
           "haraaga"],
    "ar": ["بالخطا", "عن طريق الخطا", "ارجع المبلغ", "تحويل", "رصيد", "محفظه"],
    "en": ["by mistake", "wrong number", "send it back", "refund", "transfer", "balance",
           "mobile money", "wallet"],
    "ar_latn": ["bil ghalat", "bel 8alat", "ghalat", "rja3 el flous"],
}

# "To release / unlock / activate" the money: with a fee and an announced sum, the classic
# "pay to receive money you already got" scam. Kept to purpose phrases, not states ("on hold").
RELEASE = {
    "fr": ["pour debloquer", "pour liberer", "pour recevoir", "pour activer", "pour encaisser",
           "frais de deblocage", "frais de liberation", "frais d'activation"],
    "so": ["si lacagta loo furo", "loo furo", "sii daayo", "si aad u hesho", "si loo fasaxo", "si loo furo"],
    "ar": ["لتحرير", "لفك", "لاستلام", "لاستلامه", "لاستلامها", "لتفعيل", "لتفعيله", "لتفعيلها", "للافراج", "رسوم الافراج"],
    "en": ["to unlock", "to release", "release fee", "unlock fee", "to activate", "to receive your", "to claim"],
}

CLICK = {
    "fr": ["cliquez", "clique", "cliquer", "ouvrez le lien", "suivez le lien", "lien ci-dessous",
           "lien suivant", "connectez-vous"],
    "so": ["riix", "linkiga", "linkigan", "xiriirka", "fur"],
    "ar": ["اضغط", "انقر", "الرابط", "ادخل على"],
    "en": ["click", "tap the link", "follow the link", "log in", "open the link", "link below"],
    "ar_latn": ["edghat", "odghot", "el link", "rabet"],
}

ACCOUNT = {
    "fr": ["votre compte", "ton compte", "votre carte sim", "votre ligne", "votre numero"],
    "so": ["akoonkaaga", "koontadaada", "sim-kaaga", "khadkaaga", "lambarkaaga"],
    "ar": ["حسابك", "شريحتك", "خطك", "رقمك"],
    "en": ["your account", "your sim", "your line", "your number"],
}

# Phrases of a genuine transaction notice (receipt, transfer, deposit, balance).
# Used with money_amount and the ABSENCE of any scam signal (see features.extract).
TRANSACTION = {
    "fr": ["vous avez recu", "vous avez envoye", "nouveau solde", "solde disponible", "votre solde est",
           "depot de", "retrait de", "a ete credite", "paiement effectue", "transaction reussie", "transfert effectue"],
    "so": ["waxaad heshay", "waxaad ka heshay", "waxaad u dirtay", "haraaga cusub", "haraagaagu", "haraagaaga",
           "haraaga hadda", "lagu soo shubay", "laguu soo diray", "waxaad la baxday", "waa la bixiyay",
           "ku shubatay"],
    "ar": ["استلمت", "تم تحويل", "تم ايداع", "الرصيد الجديد", "رصيدك الحالي", "الرصيد المتاح", "تم سحب",
           "تم شحن رصيدك", "تم الدفع"],
    "en": ["you received", "you sent", "new balance", "available balance", "your balance is", "cash withdrawal",
           "deposit of", "payment of", "has been credited", "bill paid"],
}

# Verbs asking the reader to call or contact someone (excluded from transaction notices).
CALL_REQUEST = {
    "fr": ["appelez", "rappelez", "contactez", "appelle"],
    "so": ["wac", "soo wac", "nala soo xiriir"],
    "ar": ["اتصل", "اتصلي", "كلمنا"],
    "en": ["call", "contact us", "ring"],
}

# --- URL lexicons ---------------------------------------------------------------
SHORTENERS = {
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd", "cutt.ly", "rb.gy",
    "shorturl.at", "tiny.cc", "s.id", "rebrand.ly", "t.ly", "buff.ly",
    # fictitious shorteners used in the SYNTHETIC corpus
    "lnk.test", "cut.example", "sho.rt.test", "go2.invalid",
}

SUSPICIOUS_TLDS = {
    "xyz", "top", "click", "buzz", "tk", "ml", "ga", "cf", "gq", "icu", "cyou", "rest",
    "monster", "zip", "mov", "support", "loan", "win", "bid", "work", "kim", "country",
    "live", "online", "site", "info",
}

# Brands / institutions worth protecting. ``official`` lists the only registered
# domains allowed to carry the brand. Fictitious brands are those used in the
# SYNTHETIC corpus; real Djiboutian names are listed only so that look-alike
# domains can be *detected* (defensive use) -- to be confirmed with the ANC.
BRANDS = {
    # fictitious (synthetic corpus)
    "dcash": {"official": {"dcash.example"}, "fictitious": True},
    "sahalpay": {"official": {"sahalpay.example"}, "fictitious": True},
    "djibtel": {"official": {"djibtel.example"}, "fictitious": True},
    "telehorn": {"official": {"telehorn.example"}, "fictitious": True},
    "hornbank": {"official": {"hornbank.example"}, "fictitious": True},
    "postedj": {"official": {"postedj.example"}, "fictitious": True},
    # real institutions (detection only; official domains to be validated by the ANC)
    "djiboutitelecom": {"official": {"djiboutitelecom.dj"}, "fictitious": False},
    "dmoney": {"official": set(), "fictitious": False},
    "waafi": {"official": set(), "fictitious": False},
    "anc": {"official": set(), "fictitious": False},
    "cnss": {"official": set(), "fictitious": False},
}
