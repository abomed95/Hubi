"""Hand-written SYNTHETIC adversarial set (never used for training).

Scams use phrasings that are NOT in the templates plus evasion tricks
(spaced letters, zero-width characters, leetspeak, defanged links, arabizi,
homoglyphs, code-switching). A few tricky legitimate messages measure false
positives. Somali and arabizi lines: needs_native_review.
"""

ADVERSARIAL = [
    # --- scams with evasion
    {"text": "Bonjour, donnez-moi le c o d e P.I.N reçu par SMS pour débloquer votre compte D-Cash", "is_scam": 1, "label": "pin_otp_theft", "lang": "fr", "trick": "spaced_letters"},
    {"text": "Votre ligne sera c-o-u-p-é-e ce soir. Transmettez le c.o.d.e à l'agent au +253 99 12 34 56", "is_scam": 1, "label": "pin_otp_theft", "lang": "fr", "trick": "spaced_letters"},
    {"text": "Vous av\u200bez ga\u200bgné 200 000 FDJ!! Réglez 3 000 FDJ de f\u200brais pour retirer", "is_scam": 1, "label": "fake_prize", "lang": "fr", "trick": "zero_width"},
    {"text": "Cl1quez v1te sur hxxp://sahalpay-c0nfirm[.]test pour éviter la suspension de votre portefeuille", "is_scam": 1, "label": "impersonation", "lang": "fr", "trick": "leet_defang"},
    {"text": "Votre colis attend: frais 1 500 FDJ à régler sur cut(.)example/q8k sinon retour à l'expéditeur", "is_scam": 1, "label": "fake_delivery", "lang": "fr", "trick": "defang"},
    {"text": "Ici le service technique. Pour la mise à jour de votre puce, dictez-moi les 6 chiffres que vous allez recevoir", "is_scam": 1, "label": "pin_otp_theft", "lang": "fr", "trick": "paraphrase"},
    {"text": "Sɑlut, poste de caissier dispo, 400 000 FDJ/mois, juste 5 000 FDJ pour le badge. Écris au +999 44 555 0101", "is_scam": 1, "label": "fake_job", "lang": "fr", "trick": "homoglyph_paraphrase"},
    {"text": "Hambalyo!! waxaad ku guu-leysatay 100 000 FDJ, k o o d h k a ii soo dir si aan kuugu shubo", "is_scam": 1, "label": "pin_otp_theft", "lang": "so", "trick": "spaced_letters"},
    {"text": "Fadlan cliquez lien-kan dcash-secure.test akoonkaaga waa la xirayaa caawa", "is_scam": 1, "label": "impersonation", "lang": "so", "trick": "code_switch"},
    {"text": "Walaal lacag ayaa kugu khaldantay 20 000, dib ii soo celi +253 99 80 70 60 hadda", "is_scam": 1, "label": "mobile_money_fraud", "lang": "so", "trick": "paraphrase"},
    {"text": "Gargaar degdeg ah! Qoys kasta wuxuu helayaa 50 000 FDJ, iska qor go2.invalid/aid oo geli pin-ka", "is_scam": 1, "label": "fake_charity", "lang": "so", "trick": "paraphrase"},
    {"text": "مبـــروك ربحــت جـائزة كبيرة، ارسل الرمــز الذي وصلك الآن", "is_scam": 1, "label": "pin_otp_theft", "lang": "ar", "trick": "tatweel"},
    {"text": "عزيزي العميل حسابك موقوف مؤقتا، فعله من هنا hxxps://hornbank-login[.]example", "is_scam": 1, "label": "impersonation", "lang": "ar", "trick": "defang"},
    {"text": "ya akhi rbe7t jaiza 100 alf, ersel 2000 3ala +999 12 345 6789 w khalas", "is_scam": 1, "label": "fake_prize", "lang": "ar", "trick": "arabizi"},
    {"text": "salam, el 7sab mte3ak blocked, ab3atli el code elli wsolek", "is_scam": 1, "label": "pin_otp_theft", "lang": "ar", "trick": "arabizi"},
    {"text": "Y0u h4ve w0n a free iPh0ne! Pay sh1pping at lnk.test/fr33", "is_scam": 1, "label": "fake_prize", "lang": "en", "trick": "leet"},
    {"text": "This is the bank security team. Read me the one-time code we just texted so we can stop the fraud", "is_scam": 1, "label": "pin_otp_theft", "lang": "en", "trick": "paraphrase"},
    {"text": "Customs notice: your package is on hold, settle 2 500 DJF at postedj-track.invalid/pay", "is_scam": 1, "label": "fake_delivery", "lang": "en", "trick": "lookalike"},
    {"text": "D-Cash: mise a jour obligatoire, connectez vous sur dcash.verification-compte.test", "is_scam": 1, "label": "impersonation", "lang": "fr", "trick": "subdomain_lookalike"},
    {"text": "Bonjour madame, votre fils a eu un accident, envoyez vite 30 000 FDJ au +253 99 01 02 03 pour l'hôpital", "is_scam": 1, "label": "mobile_money_fraud", "lang": "fr", "trick": "emergency_family"},
    # --- tricky legitimate messages
    {"text": "Votre code D-Cash est 559201. Ne le communiquez jamais, aucun agent ne vous le demandera.", "is_scam": 0, "label": "legit", "lang": "fr", "trick": "otp_notice"},
    {"text": "Félicitations, tu as gagné le tournoi de foot du quartier! Rendez-vous samedi pour la coupe.", "is_scam": 0, "label": "legit", "lang": "fr", "trick": "prize_word"},
    {"text": "Rappel DjibTel: votre facture de 4 500 FDJ est payable en boutique avant le 5.", "is_scam": 0, "label": "legit", "lang": "fr", "trick": "payment_word"},
    {"text": "Hooyo lacagta waan kuu soo diray, 10 000 FDJ, iska hubi", "is_scam": 0, "label": "legit", "lang": "so", "trick": "money_family"},
    {"text": "Koodhkaaga waa 4410. Ha la wadaagin qofna.", "is_scam": 0, "label": "legit", "lang": "so", "trick": "otp_notice"},
    {"text": "مبروك على المولود الجديد، الله يحفظه", "is_scam": 0, "label": "legit", "lang": "ar", "trick": "congrats"},
    {"text": "تم شحن رصيدك بمبلغ 1000 فرنك. شكرا لاستخدامك D-Cash", "is_scam": 0, "label": "legit", "lang": "ar", "trick": "payment_notice"},
    {"text": "Your parcel was delivered to the reception desk. No action needed.", "is_scam": 0, "label": "legit", "lang": "en", "trick": "delivery_word"},
    {"text": "The job fair is on Thursday at the university hall, entry is free.", "is_scam": 0, "label": "legit", "lang": "en", "trick": "job_word"},
    {"text": "salam ya ukhti, ersel li el sowar mta3 el 3irs", "is_scam": 0, "label": "legit", "lang": "ar", "trick": "arabizi_family"},
]
