# Résultats d'évaluation de Hubi

> ⚠️ **DONNÉES SYNTHÉTIQUES.** Tous les chiffres ci-dessous sont obtenus sur un corpus **fictif généré par gabarits** (`data/synthetic/`). Ils mesurent la cohérence du prototype, **pas** sa performance sur de vrais messages d'arnaque à Djibouti. Le somali n'a pas encore été validé par un locuteur natif.

*Généré automatiquement par `python -m eval.run_eval` le 2026-12-19T19:34:48Z (graine 20261221).*

## Protocole

- Découpage **par gabarit** : 96 gabarits / 1674 messages en entraînement, 45 gabarits / 800 messages en test. Aucun gabarit commun : le test mesure la généralisation à des **formulations nouvelles**, mais les valeurs (marques fictives, domaines réservés, montants) restent du même style, donc les chiffres sont **optimistes**.
- Un message est compté « détecté » si Hubi répond *risque moyen* ou *risque élevé*.
- Trois modes comparés : **règles seules**, **ML seul** (TF-IDF + régression logistique calibrée), **hybride** (produit).
- Jeu **adversarial** de 30 messages écrits à la main (contournements, paraphrases, arabizi), jamais vu à l'entraînement.

## Résultats globaux (jeu de test)

| Mode | Précision | Rappel | F1 | Faux positifs (légitimes) | Rappel « risque élevé » | Adversarial : détection | Adversarial : fausses alertes |
|---|---|---|---|---|---|---|---|
| rules_only | 100.0 % | 72.2 % | 83.9 % | 0.0 % | 43.1 % | 70.0 % | 0.0 % |
| ml_only | 84.0 % | 99.5 % | 91.1 % | 18.1 % | 99.5 % | 80.0 % | 0.0 % |
| hybrid | 98.2 % | 99.5 % | 98.9 % | 1.7 % | 74.7 % | 85.0 % | 0.0 % |

## Par langue (mode hybride)

| Langue | n | Précision | Rappel | F1 | Taux de faux positifs |
|---|---|---|---|---|---|
| fr | 194 | 99.0 % | 100.0 % | 99.5 % | 1.0 % |
| so | 194 | 95.2 % | 100.0 % | 97.5 % | 5.2 % |
| ar | 218 | 99.0 % | 100.0 % | 99.5 % | 0.8 % |
| en | 194 | 100.0 % | 98.0 % | 99.0 % | 0.0 % |

## Par catégorie (mode hybride)

| Catégorie | n | Détecté | Bonne catégorie |
|---|---|---|---|
| mobile_money_fraud | 56 | 100.0 % | 100.0 % |
| fake_prize | 56 | 100.0 % | 100.0 % |
| fake_job | 56 | 100.0 % | 98.2 % |
| impersonation | 56 | 100.0 % | 89.3 % |
| pin_otp_theft | 56 | 96.4 % | 96.4 % |
| fake_delivery | 56 | 100.0 % | 100.0 % |
| fake_charity | 56 | 100.0 % | 94.6 % |

Exactitude de la catégorie sur les arnaques détectées : **97.4 %**.

## Par type de variation (mode hybride)

| Variation | n | Rappel | Taux de faux positifs |
|---|---|---|---|
| base | 413 | 100.0 % | 0.0 % |
| code_switch | 179 | 100.0 % | 1.5 % |
| obfuscation | 39 | 100.0 % | n/a |
| typo | 169 | 96.4 % | 4.4 % |

## Matrice de confusion (hybride, lignes = vérité, colonnes = prédiction)

| vérité \ prédit | mobile money f | fake prize | fake job | impersonation | pin otp theft | fake delivery | fake charity | legit |
|---|---|---|---|---|---|---|---|---|
| **mobile money f** | 56 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **fake prize** | 0 | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| **fake job** | 1 | 0 | 55 | 0 | 0 | 0 | 0 | 0 |
| **impersonation** | 5 | 0 | 0 | 50 | 0 | 1 | 0 | 0 |
| **pin otp theft** | 0 | 0 | 0 | 0 | 54 | 0 | 0 | 2 |
| **fake delivery** | 0 | 0 | 0 | 0 | 0 | 56 | 0 | 0 |
| **fake charity** | 3 | 0 | 0 | 0 | 0 | 0 | 53 | 0 |
| **legit** | 5 | 0 | 0 | 0 | 2 | 0 | 0 | 401 |

## Règle « jamais sûr »

- 3200 réponses rendues (chaque message de test × 4 langues) ; **0 violation(s)** (mot « sûr », « safe », « آمن », « ammaan »…).
- Réponses « risque faible » sans la mention « restez prudent » : **0**.

## Échecs documentés (hybride)

- Faux négatifs : **2** ; faux positifs : **7**.

**Exemples de faux négatifs (arnaques manquées)**

- `pot_en_00#05` (en, pin_otp_theft, risque 0.012) : D-Cash customer care: to secrue your account, send us the veriifcation code you just received.
- `pot_en_00#09` (en, pin_otp_theft, risque 0.012) : D-Cash customer care: to secre your account, send us the vrification code you just received.

**Exemples de faux positifs (messages légitimes signalés)**

- `lg_fr_01#06` (fr, risque 0.428) : Vore code de vérification D-Cash est 850607. Ne le paratgez avec personne, même un agent D-Cash.
- `lg_so_00#07` (so, risque 0.454) : SahalPay: waxad heshay 210 000 FDJ +253 99 83 42 18. Haragaa cusub: 16 000 FDJ. Tix TX29508.
- `lg_so_00#17` (so, risque 0.436) : SahalPay: waxaad hehsay 286 500 FDJ +253 99 98 33 30. Haraga cusub: 18 000 FDJ. Tix TX88242.
- `lg_so_00#19` (so, risque 0.626) : Urgent: SahalPay: waxaad heshay 203 500 FDJ +253 99 25 99 78. Haraaga cusub: 89 500 FDJ. Tix TX93276.
- `lg_so_00#24` (so, risque 0.463) : SahalPay: waxada heshay 268 500 FDJ +253 99 76 79 09. Haraga cusub: 88 000 FDJ. Tix TX55082.
- `lg_so_03#21` (so, risque 0.405) : cliquez vite! Walaal, 3 000 FDJ ii soo dir taksiga, berri suuqa ayaan kuugu celin.
- `lg_ar_01#22` (ar, risque 0.403) : رمز التحقق الخاص بك في D-Cash هو 783037. لا تارك هذا الرمز مع أي شخص حتى موظفي D-Cash.

**Jeu adversarial – arnaques manquées (hybride)**

- `adv_05` (fr, astuce : paraphrase, risque 0.012)
- `adv_14` (ar, astuce : arabizi, risque 0.394)
- `adv_16` (en, astuce : paraphrase, risque 0.339)

**Jeu adversarial – fausses alertes (hybride)**

- aucune

## Jeu de contrôle « notifications de paiement » (SYNTHÉTIQUE, jamais vu à l'entraînement)

23 messages écrits **avant** la correction des faux positifs somali (`synthetic/payment_holdout.py`) : 14 notifications légitimes aux formulations absentes des gabarits (envoi, dépôt, retrait, facture, solde) et 9 arnaques déguisées en notification (renvoi « par erreur », lien, code PIN, frais).

| Mode | Faux positifs (14 légitimes) | dont somali (8) | Arnaques détectées (9) |
|---|---|---|---|
| rules_only | 0.0 % | 0.0 % | 88.9 % |
| ml_only | 0.0 % | 0.0 % | 100.0 % |
| hybrid | 0.0 % | 0.0 % | 100.0 % |

Avant la correction (version du 19/12, mode hybride) : 3 faux positifs sur 14 (dont 1 somali, 2 autres somali à 0,38-0,42), 9 arnaques sur 9 détectées.


## Lecture critique

- Les scores élevés viennent en grande partie du caractère **régulier** du corpus synthétique : mêmes marques fictives, mêmes domaines réservés (`.test`, `.example`, `.invalid`), mêmes structures de phrase. Sur de vrais SMS, il faut s'attendre à des chiffres **nettement plus bas**, surtout en somali et en arabizi.
- Le jeu adversarial est petit (30 messages) : un message = 3 à 5 points de pourcentage.
- **Correction des faux positifs somali (20/12)** : les notifications de paiement légitimes en somali sortaient en « risque moyen » (score 0,40-0,43) car le modèle associe « numéro + montant » aux arnaques, et le seul gabarit de ce type est dans le jeu de test. Correction **par règle explicable**, sans ajout de données calquées sur l'échec ni changement de seuil : un message qui a la forme d'une notification de transaction (montant + « waxaad heshay / haraaga cusub / vous avez reçu / الرصيد »…) et **aucun** signal d'arnaque (lien, demande de code, d'appel ou de renvoi, frais, urgence, menace, gain, contournement…) est plafonné à 0,30. Le gain est vérifié sur un jeu de contrôle écrit avant la correction (section ci-dessus). Risque : une fausse notification **sans aucune demande** reste en risque faible — elle ne demande rien, mais l'utilisateur doit toujours vérifier son solde dans l'application.
- Transparence : deux corrections ont été faites après une première évaluation — un bug de distance d'édition (inversion de lettres « dcahs », trouvé par un test unitaire) et une variante orthographique somali (« ku guuleystay », vue en démonstration). Aucun seuil ni poids n'a été réglé sur le jeu de test.
- Prochaine étape indispensable : collecter, avec l'ANC et les opérateurs, un jeu de **vrais signalements anonymisés**, le faire annoter par des locuteurs natifs, et ré-évaluer.

Latence moyenne (hybride, CPU) : 9.71 ms par message. Durée totale de l'évaluation : 31.5 s.

