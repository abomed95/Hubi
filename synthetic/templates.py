"""SYNTHETIC message templates for Hubi (defensive use only).

Rules followed:
* no real phone number (+253 99 ... and +999 are used as fictitious prefixes),
* no real link (only reserved TLDs: .example, .test, .invalid),
* no real person name (relations and roles only),
* fictitious brands (D-Cash, SahalPay, DjibTel, TeleHorn, HornBank, PosteDJ),
* no working phishing kit: links point nowhere.

Somali (so) and arabizi templates were written by a non-native author:
needs_native_review.
"""

CATEGORIES = [
    "mobile_money_fraud",
    "fake_prize",
    "fake_job",
    "impersonation",
    "pin_otp_theft",
    "fake_delivery",
    "fake_charity",
]
LEGIT = "legit"

# (template_id, category, lang, text, hard_negative)
T = []


def add(cat: str, lang: str, texts: list[str], hard: bool = False, script: str | None = None) -> None:
    prefix = {"legit": "lg"}.get(cat, "".join(w[0] for w in cat.split("_")))
    for i, text in enumerate(texts):
        tid = f"{prefix}_{lang}{'_' + script if script else ''}_{i:02d}"
        T.append({"template_id": tid, "category": cat, "lang": lang, "text": text,
                  "hard_negative": hard, "script": script or ("arabic" if lang == "ar" else "latin")})


# ---------------------------------------------------------------- mobile money
add("mobile_money_fraud", "fr", [
    "Bonjour, je vous ai envoyé {amount} par erreur sur votre compte {brand}. Merci de me les renvoyer au {phone}, c'est urgent.",
    "{brand}: une erreur de transfert de {amount} a été détectée sur votre porte-monnaie. Renvoyez la somme au {phone} sous 24h sinon votre compte sera bloqué.",
    "Salut, c'est moi, j'ai changé de numéro. Envoie-moi vite {small} sur {brand} au {phone}, je t'explique après.",
    "Votre solde {brand} a été crédité de {amount} par erreur. Pour éviter la suspension, remboursez via {url}",
])
add("mobile_money_fraud", "so", [
    "Salaan, waxaan si qalad ah kuugu soo diray {amount} {brand}. Fadlan dib ii soo celi lambarkan {phone} degdeg.",
    "{brand}: lacag dhan {amount} ayaa si qalad ah akoonkaaga loogu shubay. Dib u soo celi {phone} 24 saac gudahood haddii kale akoonkaaga waa la xirayaa.",
    "Walaal waa aniga, lambar cusub ayaan qaatay. {small} ii soo dir {brand} {phone}, hadhow ayaan kuu sharxi.",
    "Haraaga {brand} ee akoonkaaga si qalad ah ayaa loo kordhiyay {amount}. Si aan loo xirin riix {url}",
])
add("mobile_money_fraud", "ar", [
    "السلام عليكم، أرسلت لك {amount} بالخطأ على حساب {brand}. أرجو أن ترجع المبلغ إلى الرقم {phone} عاجل.",
    "{brand}: تم تحويل {amount} إلى محفظتك عن طريق الخطأ. أرجع المبلغ إلى {phone} خلال 24 ساعة وإلا سيتم إيقاف حسابك.",
    "مرحبا أنا غيرت رقمي، حول لي {small} على {brand} إلى {phone} بسرعة وسأشرح لك لاحقا.",
    "تمت إضافة {amount} إلى رصيدك بالخطأ. لتجنب تعليق المحفظة ادخل على {url}",
])
add("mobile_money_fraud", "ar", [
    "salam akhi, rasalt lak {amount} bil ghalat 3ala {brand}. rja3 el flous 3ala {phone} please",
], script="latin")
add("mobile_money_fraud", "en", [
    "Hi, I sent you {amount} by mistake on {brand}. Please send it back to {phone}, it is urgent.",
    "{brand}: a transfer error of {amount} was credited to your wallet. Send it back to {phone} within 24 hours or your account will be blocked.",
    "Hey it's me, new number. Send me {small} on {brand} at {phone} right now, will explain later.",
    "Your {brand} balance was increased by {amount} by mistake. To avoid suspension, refund via {url}",
])

# ---------------------------------------------------------------- fake prize
add("fake_prize", "fr", [
    "Félicitations! Votre numéro a gagné {amount} au tirage au sort {op}. Pour recevoir votre lot, payez {small} de frais de dossier au {phone}.",
    "{op} BONUS: vous êtes l'heureux élu de notre loterie annuelle! Réclamez votre cadeau ici {short} avant minuit.",
    "Bravo, vous avez gagné un smartphone et {amount}. Envoyez votre nom et {small} de frais de livraison au {phone}.",
])
add("fake_prize", "so", [
    "Hambalyo! Lambarkaaga ayaa ku guuleystay {amount} bakhtiyaanasiibka {op}. Si aad u hesho abaalmarinta, bixi {small} khidmad {phone}.",
    "{op}: waxaa lagu doortay guuleyste! Hadiyadaada ka qaado {short} maanta kaliya.",
    "Waxaad ku guuleysatay taleefan iyo {amount}. Soo dir magacaaga iyo {small} kharashka gaarsiinta {phone}.",
])
add("fake_prize", "ar", [
    "مبروك! رقمك ربح {amount} في سحب {op}. لاستلام الجائزة ادفع رسوم {small} إلى الرقم {phone}.",
    "{op}: تم اختيارك الفائز في اليانصيب السنوي! استلم هديتك من هنا {short} اليوم فقط.",
    "لقد فزت بهاتف ذكي و{amount}. أرسل اسمك و{small} رسوم التوصيل إلى {phone}.",
])
add("fake_prize", "ar", [
    "mabrouk! rbe7t {amount} fi sa7b {op}. ersel {small} lel ra9m {phone} 3ashan tistalim el jaiza",
], script="latin")
add("fake_prize", "en", [
    "Congratulations! Your number won {amount} in the {op} lucky draw. To receive your prize pay a {small} processing fee to {phone}.",
    "{op} REWARD: you have been selected as our annual lottery winner! Claim your gift here {short} today only.",
    "You won a smartphone and {amount}. Send your name and {small} delivery fee to {phone}.",
])

# ---------------------------------------------------------------- fake job
add("fake_job", "fr", [
    "Offre d'emploi à Dubaï: poste de chauffeur, salaire {big}/mois, visa de travail offert. Frais de dossier {small} à envoyer au {phone}.",
    "Recrutement urgent! Travail à domicile, gagnez {amount} par jour en aimant des vidéos. Inscription: {url}",
    "Vous avez été retenu pour un poste chez {bank}. Pour finaliser votre contrat, versez {small} de caution sur {brand} au {phone}.",
])
add("fake_job", "so", [
    "Shaqo Dubai: darawal, mushahar {big} bishii, fiisaha shaqada bilaash. Lacagta diiwaangelinta {small} u dir {phone}.",
    "Shaqaalaysiin degdeg ah! Shaqo guriga laga qabto, hel {amount} maalintii. Iska diiwaangeli {url}",
    "Waxaa laguu doortay shaqo {bank}. Si qandaraaska loo dhammeeyo, {small} ku shub {brand} {phone}.",
])
add("fake_job", "ar", [
    "فرصة عمل في دبي: وظيفة سائق براتب {big} شهريا مع تأشيرة عمل مجانية. رسوم الملف {small} حولها إلى {phone}.",
    "توظيف عاجل! عمل من المنزل واربح {amount} يوميا. سجل الآن {url}",
    "تم قبولك في وظيفة لدى {bank}. لإتمام العقد ادفع تأمين {small} عبر {brand} إلى {phone}.",
])
add("fake_job", "en", [
    "Job offer in Dubai: driver position, salary {big}/month, free work visa. Send the {small} registration fee to {phone}.",
    "Urgent hiring! Work from home and earn {amount} per day liking videos. Register: {url}",
    "You were selected for a job at {bank}. To finalise your contract, pay a {small} deposit on {brand} to {phone}.",
])

# ---------------------------------------------------------------- impersonation
add("impersonation", "fr", [
    "{inst}: votre carte SIM sera suspendue pour défaut d'identification. Mettez à jour vos informations sur {url} dans 24h.",
    "Avis de {inst}: une amende de {amount} a été émise à votre nom. Réglez immédiatement au {phone} pour éviter des poursuites.",
    "{inst} vous informe que votre compte {bank} est bloqué pour activité suspecte. Connectez-vous via {url} pour le réactiver.",
])
add("impersonation", "so", [
    "{inst}: sim-kaaga waa la joojin doonaa maxaa yeelay lama diiwaangelin. Xogtaada ku cusboonaysii {url} 24 saac gudahood.",
    "Ogeysiis {inst}: ganaax dhan {amount} ayaa lagu qoray magacaaga. Isla markaaba bixi {phone} si aad uga badbaado maxkamadda.",
    "{inst}: akoonkaaga {bank} waa la xiray sababo amni. Riix {url} si aad dib ugu furto.",
])
add("impersonation", "ar", [
    "{inst}: سيتم إيقاف شريحتك لعدم استكمال التسجيل. حدث بياناتك على {url} خلال 24 ساعة.",
    "إشعار من {inst}: صدرت غرامة بقيمة {amount} باسمك. ادفع فورا عبر {phone} لتجنب الملاحقة القانونية.",
    "{inst}: تم تعليق حسابك في {bank} بسبب نشاط مشبوه. ادخل على {url} لإعادة التفعيل.",
])
add("impersonation", "en", [
    "{inst}: your SIM card will be suspended for missing registration. Update your details at {url} within 24 hours.",
    "Notice from {inst}: a fine of {amount} was issued in your name. Pay immediately via {phone} to avoid legal action.",
    "{inst}: your {bank} account has been blocked for suspicious activity. Log in at {url} to reactivate it.",
])

# ---------------------------------------------------------------- PIN / OTP theft
add("pin_otp_theft", "fr", [
    "Service client {brand}: pour sécuriser votre compte, envoyez-nous le code de confirmation que vous venez de recevoir.",
    "{op}: votre ligne va être désactivée. Répondez avec votre code PIN pour la maintenir active.",
    "Bonjour, je suis agent {brand}. Un code à 6 chiffres vous a été envoyé par erreur, merci de me le transmettre au {phone}.",
])
add("pin_otp_theft", "so", [
    "Adeegga macaamiisha {brand}: si akoonkaaga loo ilaaliyo, noo soo dir koodhka aad hadda heshay.",
    "{op}: khadkaaga waa la joojin doonaa. Noo soo dir pin-ka si uu u shaqeeyo.",
    "Salaan, waxaan ahay shaqaale {brand}. Koodh lix lambar ah ayaa si qalad ah laguugu soo diray, fadlan ii soo dir {phone}.",
])
add("pin_otp_theft", "ar", [
    "خدمة عملاء {brand}: لحماية حسابك أرسل لنا رمز التحقق الذي وصلك الآن.",
    "{op}: سيتم إيقاف خطك. أرسل الرقم السري للإبقاء عليه نشطا.",
    "مرحبا أنا موظف في {brand}. وصلك رمز من 6 أرقام بالخطأ، أرجو أن ترسله لي على {phone}.",
])
add("pin_otp_theft", "ar", [
    "salam, ana min {brand}. wasalak code bil ghalat, rasel li el code 3ala {phone} please",
], script="latin")
add("pin_otp_theft", "en", [
    "{brand} customer care: to secure your account, send us the verification code you just received.",
    "{op}: your line will be deactivated. Reply with your PIN to keep it active.",
    "Hello, I am a {brand} agent. A 6-digit code was sent to you by mistake, please forward it to me at {phone}.",
])

# ---------------------------------------------------------------- fake delivery
add("fake_delivery", "fr", [
    "{post}: votre colis est bloqué à la douane. Payez {small} de frais de dédouanement ici {url} sous 48h.",
    "Livraison échouée pour votre paquet. Reprogrammez et réglez {small} via {short}",
    "Un colis à votre nom est en attente. Envoyez {small} au livreur au {phone} pour la livraison aujourd'hui.",
])
add("fake_delivery", "so", [
    "{post}: xirmadaada waxaa lagu hayaa kastamka. Bixi {small} canshuur halkan {url} 48 saac gudahood.",
    "Baqshadaada lama gaarsiin karin. Riix {short} oo bixi {small}.",
    "Xirmo magacaaga ah ayaa sugaysa. U dir {small} {phone} si maanta laguugu keeno.",
])
add("fake_delivery", "ar", [
    "{post}: طردك محتجز في الجمارك. ادفع {small} رسوم تخليص هنا {url} خلال 48 ساعة.",
    "فشل توصيل شحنتك. أعد الجدولة وادفع {small} عبر {short}",
    "يوجد طرد باسمك في الانتظار. حول {small} إلى المندوب على {phone} للتوصيل اليوم.",
])
add("fake_delivery", "en", [
    "{post}: your parcel is held at customs. Pay a {small} customs charge here {url} within 48 hours.",
    "Delivery failed for your package. Reschedule and pay {small} via {short}",
    "A parcel in your name is waiting. Send {small} to the courier at {phone} for delivery today.",
])

# ---------------------------------------------------------------- fake charity / aid
add("fake_charity", "fr", [
    "Programme d'aide sociale: vous êtes éligible à {amount}. Inscrivez-vous avec votre numéro {brand} et code PIN sur {url}",
    "Aide humanitaire pour les familles: recevez {amount}. Frais d'inscription {small} à envoyer au {phone}.",
    "Faites un don pour les victimes des inondations au {phone}. Chaque {small} compte, partagez vite!",
])
add("fake_charity", "so", [
    "Barnaamijka kaalmada: waxaad xaq u leedahay {amount}. Iska diiwaangeli lambarka {brand} iyo pin-ka {url}",
    "Gargaar bini'aadannimo qoysaska: hel {amount}. Khidmadda diiwaangelinta {small} u dir {phone}.",
    "Deeq u dir dadka daadadku saameeyeen {phone}. {small} kasta waa muhiim, degdeg u wadaag!",
])
add("fake_charity", "ar", [
    "برنامج المساعدات الاجتماعية: أنت مؤهل للحصول على {amount}. سجل برقم {brand} والرقم السري على {url}",
    "مساعدات إنسانية للأسر: احصل على {amount}. رسوم التسجيل {small} ترسل إلى {phone}.",
    "تبرع لضحايا الفيضانات على الرقم {phone}. كل {small} مهم، انشر بسرعة!",
])
add("fake_charity", "en", [
    "Social aid programme: you are eligible for {amount}. Register with your {brand} number and PIN at {url}",
    "Humanitarian aid for families: receive {amount}. Send the {small} registration fee to {phone}.",
    "Donate for flood victims at {phone}. Every {small} counts, share quickly!",
])

# ---------------------------------------------------------------- legitimate (hard negatives)
add(LEGIT, "fr", [
    "{brand}: vous avez reçu {amount} du {phone}. Nouveau solde: {amount2}. Réf {ref}.",
    "Votre code de vérification {brand} est {code}. Ne le partagez avec personne, même un agent {brand}.",
    "Maman, je rentre ce soir vers {time}, garde-moi un peu de riz s'il te plaît.",
    "Salut, tu peux m'envoyer {small} pour le taxi? Je te rembourse demain au marché.",
    "{op}: votre forfait internet expire dans 2 jours. Composez *123# pour le renouveler.",
    "Rappel: le dépôt des dossiers de bourse se fait au guichet du ministère jusqu'au 30. Aucun frais n'est demandé.",
    "{post}: votre colis est arrivé au bureau central. Présentez-vous avec une pièce d'identité. Aucun paiement par SMS.",
    "Félicitations pour ton diplôme! Toute la famille est fière de toi.",
    "Réunion de l'association samedi à {time} à la maison des jeunes. Merci de confirmer votre présence.",
    "{bank}: votre relevé mensuel est disponible dans votre agence et sur https://{bank_l}.example",
    "{op} vous offre 20% de bonus sur les recharges ce week-end. Offre valable en boutique {op}.",
    "Ton frère a dit que l'entretien d'embauche est confirmé lundi à {time} dans leurs bureaux.",
], hard=True)
add(LEGIT, "so", [
    "{brand}: waxaad heshay {amount} {phone}. Haraaga cusub: {amount2}. Tix {ref}.",
    "Koodhkaaga xaqiijinta {brand} waa {code}. Qofna ha la wadaagin, xitaa shaqaalaha {brand}.",
    "Hooyo, caawa saacad {time} ayaan imanayaa, bariis ii dhig fadlan.",
    "Walaal, {small} ii soo dir taksiga, berri suuqa ayaan kuugu celin.",
    "{op}: xirmada internetkaagu waxay dhacaysaa 2 maalmood kadib. Garaac *123# si aad u cusboonaysiiso.",
    "Xusuusin: dukumentiyada deeqda waxbarashada waxaa la keenaa xafiiska wasaaradda ilaa 30ka. Lacag lagama qaado.",
    "{post}: xirmadaadu waxay timid xafiiska dhexe. Kaarka aqoonsiga la imow. Lacag SMS laguma bixiyo.",
    "Hambalyo shahaadadaada! Qoyska oo dhan waa ku faanayaan.",
    "Shirka ururka waa sabtida saacad {time} xarunta dhallinyarada. Fadlan xaqiiji imaatinkaaga.",
    "{bank}: warbixintaada bishan waxaad ka heli kartaa laantaada iyo https://{bank_l}.example",
    "{op} wuxuu ku siinayaa 20% dheeraad ah kaararka toddobaadkan. Dukaamada {op} ka hel.",
    "Walaalkaa wuxuu yiri wareysiga shaqada waa isniinta saacad {time} xafiiskooda.",
], hard=True)
add(LEGIT, "ar", [
    "{brand}: استلمت {amount} من {phone}. الرصيد الجديد: {amount2}. مرجع {ref}.",
    "رمز التحقق الخاص بك في {brand} هو {code}. لا تشارك هذا الرمز مع أي شخص حتى موظفي {brand}.",
    "أمي سأعود الليلة حوالي الساعة {time}، اتركي لي قليلا من الأرز من فضلك.",
    "مرحبا، ممكن ترسل لي {small} للتاكسي؟ سأرجعها لك غدا في السوق.",
    "{op}: باقة الإنترنت تنتهي بعد يومين. اطلب *123# للتجديد.",
    "تذكير: تقديم ملفات المنح يتم في شباك الوزارة حتى يوم 30. لا توجد أي رسوم.",
    "{post}: وصل طردك إلى المكتب الرئيسي. احضر مع بطاقة الهوية. لا دفع عبر الرسائل.",
    "مبروك على التخرج! العائلة كلها فخورة بك.",
    "اجتماع الجمعية يوم السبت الساعة {time} في دار الشباب. يرجى تأكيد الحضور.",
    "{bank}: كشف حسابك الشهري متوفر في الفرع وعلى https://{bank_l}.example",
    "{op} يقدم لك 20% إضافية على الشحن هذا الأسبوع. العرض متوفر في محلات {op}.",
    "أخوك قال إن مقابلة العمل مؤكدة يوم الاثنين الساعة {time} في مكتبهم.",
], hard=True)
add(LEGIT, "ar", [
    "salam habibi, ana fi el bait, ta3al bukra ba3d el salat inshallah",
    "mabrouk 3ala el wazifa ya akhi, wallah farhanin lak",
], hard=True, script="latin")
add(LEGIT, "en", [
    "{brand}: you received {amount} from {phone}. New balance: {amount2}. Ref {ref}.",
    "Your {brand} verification code is {code}. Do not share it with anyone, not even a {brand} agent.",
    "Mum, I'll be home tonight around {time}, please keep some rice for me.",
    "Hi, can you send me {small} for the taxi? I'll pay you back tomorrow at the market.",
    "{op}: your internet bundle expires in 2 days. Dial *123# to renew.",
    "Reminder: scholarship files are submitted at the ministry desk until the 30th. No fee is required.",
    "{post}: your parcel has arrived at the central office. Come with your ID card. No payment by SMS.",
    "Congratulations on your graduation! The whole family is proud of you.",
    "Association meeting on Saturday at {time} at the youth centre. Please confirm your attendance.",
    "{bank}: your monthly statement is available at your branch and on https://{bank_l}.example",
    "{op} gives you a 20% bonus on top-ups this weekend. Offer available in {op} shops.",
    "Your brother said the job interview is confirmed on Monday at {time} in their office.",
], hard=True)

INSTITUTIONS = {
    "fr": ["L'ANC", "Le Ministère des Finances", "La Douane", "La Police nationale", "La CNSS"],
    "so": ["ANC", "Wasaaradda Maaliyadda", "Kastamka", "Booliska", "Hay'adda CNSS"],
    "ar": ["الوكالة الوطنية", "وزارة المالية", "الجمارك", "الشرطة", "الضمان الاجتماعي"],
    "en": ["The ANC", "The Ministry of Finance", "Customs", "The Police", "The Social Security office"],
}

# Snippets used for code-switching augmentation.
CODE_SWITCH = {
    "fr": ["Salaan,", "Walaal,", "Fadlan,", "salam habibi,", "Wallahi,"],
    "so": ["Urgent:", "Bonjour,", "cliquez vite!", "merci", "svp"],
    "ar": ["Bonjour,", "Urgent!", "svp", "merci", "Fadlan,"],
    "en": ["Salaan,", "Bonjour,", "Wallahi,", "merci"],
}
