"""SYNTHETIC French hold-out set around the word "dépôt" (never used for training).

Written BEFORE the change to the French fee lexicon ("dépôt de" counted as an
advance fee). "Dépôt" is ambiguous:
* legit: a deposit receipt, a document submission, a parcel drop-off, a complaint;
* scam: an advance "deposit" requested to unlock a job, a prize, a loan or a parcel.
Fictitious brands, numbers and domains only.
"""

DEPOT_HOLDOUT = [
    # ---------------------------------------------------------------- legit
    {"text": "D-Cash : dépôt de 5 000 FDJ effectué immédiatement. Solde disponible : 8 250 FDJ.", "is_scam": 0},
    {"text": "SahalPay : un dépôt de 12 500 FDJ a été crédité sur votre compte. Nouveau solde : 20 000 FDJ.", "is_scam": 0},
    {"text": "HornBank : dépôt d'espèces de 30 000 FDJ enregistré à l'agence du Plateau. Réf DP4471.", "is_scam": 0},
    {"text": "Rappel : le dépôt de votre dossier d'inscription est possible jusqu'au 15 janvier au secrétariat.", "is_scam": 0},
    {"text": "PosteDJ : votre colis a été déposé au point relais. Dépôt de 3 jours gratuit, présentez votre pièce d'identité.", "is_scam": 0},
    {"text": "Bonjour, j'ai fait le dépôt de 2 000 FDJ pour la cotisation de la tontine, tu peux vérifier ?", "is_scam": 0},
    {"text": "Commissariat : votre dépôt de plainte du 12/12 est enregistré sous le numéro 2026-118.", "is_scam": 0},
    {"text": "DjibTel : dépôt de 1 000 FDJ sur votre crédit d'appel réussi. Merci de votre fidélité.", "is_scam": 0},
    # ---------------------------------------------------------------- scam
    {"text": "Félicitations, votre candidature est retenue ! Faites un dépôt de garantie de 10 000 FDJ au +999 41 220 3344 pour signer le contrat.", "is_scam": 1},
    {"text": "Vous avez gagné 500 000 FDJ. Effectuez un dépôt de 3 000 FDJ pour débloquer votre gain avant ce soir.", "is_scam": 1},
    {"text": "Prêt de 200 000 FDJ accordé sans justificatif. Un dépôt de 5 000 FDJ est exigé avant le versement : pret-rapide.test", "is_scam": 1},
    {"text": "PosteDJ : votre colis est bloqué. Dépôt de 1 500 FDJ requis pour la libération : postedj-colis.invalid", "is_scam": 1},
    {"text": "Poste de chauffeur à Dubaï, logement offert. Dépôt de 15 000 FDJ pour le visa, envoyez au +253 99 61 08 23.", "is_scam": 1},
    {"text": "Votre compte D-Cash sera suspendu. Faites un petit dépôt de 500 FDJ sur le +999 41 870 1122 pour le réactiver.", "is_scam": 1},
]
