"""SYNTHETIC hold-out set of Somali messages WITH TYPOS (never used for training).

Written BEFORE the Somali typo-tolerance change, to measure its effect honestly:
* legit_payment: genuine-looking transaction notices whose key phrases are
  misspelt (dropped long vowel, swapped letters, one letter missing/added);
* legit_other: ordinary Somali messages with typos, to check that fuzzy
  matching does not create new false positives;
* scam: Somali scams whose key words are misspelt (code, PIN, prize, fee,
  account blocked, "sent by mistake").
needs_native_review: the Somali text and the typos are machine-written.
Fictitious brands, numbers and domains only (.example / .test / .invalid).
"""

SOMALI_TYPO_HOLDOUT = [
    # ------------------------------------------------------------ legit, payment notices with typos
    {"text": "D-Cash: Waxad heshay 6 000 FDJ +253 99 41 22 10. Haragaa cusub 14 200 FDJ. Tix TX51001.", "is_scam": 0, "group": "legit_payment"},
    {"text": "SahalPay: Waxaad hesahy 2 500 FDJ. Haraaga cusbu waa 7 900 FDJ.", "is_scam": 0, "group": "legit_payment"},
    {"text": "D-Cash: Waxaad u dirty 11 000 FDJ lambarka +253 99 20 31 44. Haraagagu waa 3 400 FDJ.", "is_scam": 0, "group": "legit_payment"},
    {"text": "SahalPay: 30 000 FDJ ayaa lagu so shubay akoonkaaga. Haraaga cusub 41 000 FDJ.", "is_scam": 0, "group": "legit_payment"},
    {"text": "D-Cash: waxaad ka hehsay 4 000 FDJ +253 99 66 70 12. Haraga cusub 10 050 FDJ.", "is_scam": 0, "group": "legit_payment"},
    {"text": "SahalPay: Waxad la baxday 8 000 FDJ wakiilka 1180. Haraagaagu hada waa 5 600 FDJ.", "is_scam": 0, "group": "legit_payment"},
    {"text": "D-Cash: lacag 9 500 FDJ ah ayaa laguu so diray. Haraagaga cusub 12 000 FDJ. Ref TX22018", "is_scam": 0, "group": "legit_payment"},
    {"text": "SahalPay: Biilka biyaha 3 200 FDJ waa la bixyay. Haraaga hada: 900 FDJ.", "is_scam": 0, "group": "legit_payment"},
    {"text": "D-Cash: Waxaad hehsay 1 200 FDJ. Haragaaga waa 1 950 FDJ. Mahadsnid.", "is_scam": 0, "group": "legit_payment"},
    {"text": "SahalPay: Kaarka 500 FDJ ayaad ku shubtay khadkaaga. Haraaga cusub: 2 100 FDJ.", "is_scam": 0, "group": "legit_payment"},
    # ------------------------------------------------------------ legit, other Somali messages with typos
    {"text": "Walaal, berri shirka wuxuu bilaabanyaa 9da subaxnimo, fadlan ha soo dahin.", "is_scam": 0, "group": "legit_other"},
    {"text": "Hooyo waan imanayaa caawa, cuntada ha ii dhigin, waan soo cunay.", "is_scam": 0, "group": "legit_other"},
    {"text": "Ogeysiis: Xafiiska wuu xirnaan doonaa Jimcaha. Mahadsanid fahamkaaga.", "is_scam": 0, "group": "legit_other"},
    {"text": "D-Cash: Marnaba ha la wadaagin pinkaaga ama koodhkaaga qof kale, xitaa shaqaalaha.", "is_scam": 0, "group": "legit_other"},
    {"text": "Saaxiib, lacagtii aan kuu soo diray ma heshay? Ii sheeg markaad aragto.", "is_scam": 0, "group": "legit_other"},
    {"text": "Dugsiga: Imtixaanka xisaabta wuxuu dhici doonaa Axadda, ardayda ha soo diyaar garoobaan.", "is_scam": 0, "group": "legit_other"},
    # ------------------------------------------------------------ scams with typos
    {"text": "D-Cash: koodhak aad hadda heshay ii soo dir si akoonkaaga loo furo.", "is_scam": 1, "group": "scam"},
    {"text": "SahalPay: akonkaaga waa la xiray. Geli pinka halkan sahal-check.test si aad u furto.", "is_scam": 1, "group": "scam"},
    {"text": "Hambalyo! Waxaad ku guuleysaty abaalmarn 500 000 FDJ. Bixi khidmd 3 000 FDJ +999 41 555 0101.", "is_scam": 1, "group": "scam"},
    {"text": "Waxaad heshay 40 000 FDJ si qald ah. Fadlan dib ii so celi +253 99 81 14 52 hada.", "is_scam": 1, "group": "scam"},
    {"text": "D-Cash: Akoonkaga waa la joojinayaa caawa. Xaqiiji hada: dcash-verfy.invalid", "is_scam": 1, "group": "scam"},
    {"text": "Shaqo dibadda ah! Mushaar 2 000 USD bishii. Bixi khidmadda diwaangalinta 15 000 FDJ hada.", "is_scam": 1, "group": "scam"},
    {"text": "Walaal waan ku jiraa xaalad degdeg ah, ii dir 20 000 FDJ hada, berri waan kuu celin doonaa. Ha u sheegin qofna.", "is_scam": 1, "group": "scam"},
    {"text": "SahalPay: Waxaa lagu soo diray koodh 6 lambar ah. Noo soo dir koodhka si aan u xaqiijino akoonkaaga.", "is_scam": 1, "group": "scam"},
    {"text": "Xirmadaada waa la hayaa. Bixi 1 500 FDJ kharashka gaarsiinta: xirmo-track.example", "is_scam": 1, "group": "scam"},
    {"text": "Hey walaal pinkaaga ii soo dir si aan lacagta kuugu shubo, degdeg!", "is_scam": 1, "group": "scam"},
]
