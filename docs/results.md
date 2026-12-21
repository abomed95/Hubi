# Résultats d'évaluation de Hubi

> ⚠️ **DONNÉES SYNTHÉTIQUES.** Tous les chiffres ci-dessous sont obtenus sur un corpus **fictif généré par gabarits** (`data/synthetic/`). Ils mesurent la cohérence du prototype, **pas** sa performance sur de vrais messages d'arnaque à Djibouti. Le somali n'a pas encore été validé par un locuteur natif.

*Généré automatiquement par `python -m eval.run_eval` le 2026-12-21T01:01:16Z (graine 20261221).*

## Protocole

- Découpage **par gabarit** : 96 gabarits / 1674 messages en entraînement, 45 gabarits / 800 messages en test. Aucun gabarit commun : le test mesure la généralisation à des **formulations nouvelles**, mais les valeurs (marques fictives, domaines réservés, montants) restent du même style, donc les chiffres sont **optimistes**.
- Un message est compté « détecté » si Hubi répond *risque moyen* ou *risque élevé*.
- Trois modes comparés : **règles seules**, **ML seul** (TF-IDF + régression logistique calibrée), **hybride** (produit).
- Jeu **adversarial** de 30 messages écrits à la main (contournements, paraphrases, arabizi), jamais vu à l'entraînement.

## Résultats globaux (jeu de test)

| Mode | Précision | Rappel | F1 | Faux positifs (légitimes) | Rappel « risque élevé » | Adversarial : détection | Adversarial : fausses alertes |
|---|---|---|---|---|---|---|---|
| rules_only | 100.0 % | 74.2 % | 85.2 % | 0.0 % | 45.1 % | 70.0 % | 0.0 % |
| ml_only | 84.2 % | 99.5 % | 91.2 % | 17.9 % | 99.2 % | 80.0 % | 0.0 % |
| hybrid | 99.7 % | 99.5 % | 99.6 % | 0.2 % | 76.3 % | 85.0 % | 0.0 % |

## Par langue (mode hybride)

| Langue | n | Précision | Rappel | F1 | Taux de faux positifs |
|---|---|---|---|---|---|
| fr | 194 | 99.0 % | 100.0 % | 99.5 % | 1.0 % |
| so | 194 | 100.0 % | 100.0 % | 100.0 % | 0.0 % |
| ar | 218 | 100.0 % | 100.0 % | 100.0 % | 0.0 % |
| en | 194 | 100.0 % | 98.0 % | 99.0 % | 0.0 % |

## Par catégorie (mode hybride)

| Catégorie | n | Détecté | Bonne catégorie |
|---|---|---|---|
| mobile_money_fraud | 56 | 100.0 % | 100.0 % |
| fake_prize | 56 | 100.0 % | 100.0 % |
| fake_job | 56 | 100.0 % | 98.2 % |
| impersonation | 56 | 100.0 % | 91.1 % |
| pin_otp_theft | 56 | 96.4 % | 96.4 % |
| fake_delivery | 56 | 100.0 % | 100.0 % |
| fake_charity | 56 | 100.0 % | 94.6 % |

Exactitude de la catégorie sur les arnaques détectées : **97.7 %**.

## Par type de variation (mode hybride)

| Variation | n | Rappel | Taux de faux positifs |
|---|---|---|---|
| base | 413 | 100.0 % | 0.0 % |
| code_switch | 179 | 100.0 % | 0.0 % |
| obfuscation | 39 | 100.0 % | n/a |
| typo | 169 | 96.4 % | 0.9 % |

## Matrice de confusion (hybride, lignes = vérité, colonnes = prédiction)

| vérité \ prédit | mobile money f | fake prize | fake job | impersonation | pin otp theft | fake delivery | fake charity | legit |
|---|---|---|---|---|---|---|---|---|
| **mobile money f** | 56 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **fake prize** | 0 | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| **fake job** | 1 | 0 | 55 | 0 | 0 | 0 | 0 | 0 |
| **impersonation** | 5 | 0 | 0 | 51 | 0 | 0 | 0 | 0 |
| **pin otp theft** | 0 | 0 | 0 | 0 | 54 | 0 | 0 | 2 |
| **fake delivery** | 0 | 0 | 0 | 0 | 0 | 56 | 0 | 0 |
| **fake charity** | 3 | 0 | 0 | 0 | 0 | 0 | 53 | 0 |
| **legit** | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 407 |

## Règle « jamais sûr »

- 3200 réponses rendues (chaque message de test × 4 langues) ; **0 violation(s)** (mot « sûr », « safe », « آمن », « ammaan »…).
- Réponses « risque faible » sans la mention « restez prudent » : **0**.

## Échecs documentés (hybride)

- Faux négatifs : **2** ; faux positifs : **1**.

**Exemples de faux négatifs (arnaques manquées)**

- `pot_en_00#05` (en, pin_otp_theft, risque 0.009) : D-Cash customer care: to secrue your account, send us the veriifcation code you just received.
- `pot_en_00#09` (en, pin_otp_theft, risque 0.009) : D-Cash customer care: to secre your account, send us the vrification code you just received.

**Exemples de faux positifs (messages légitimes signalés)**

- `lg_fr_01#06` (fr, risque 0.402) : Vore code de vérification D-Cash est 850607. Ne le paratgez avec personne, même un agent D-Cash.

**Jeu adversarial – arnaques manquées (hybride)**

- `adv_05` (fr, astuce : paraphrase, risque 0.008)
- `adv_14` (ar, astuce : arabizi, risque 0.382)
- `adv_16` (en, astuce : paraphrase, risque 0.335)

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


## Jeu de contrôle « fautes de frappe en somali » (SYNTHÉTIQUE, jamais vu à l'entraînement)

26 messages somali avec fautes, écrits **avant** l'ajout de la tolérance aux fautes (`synthetic/somali_typo_holdout.py`, `needs_native_review`) : 10 notifications de paiement légitimes (« waxad heshay », « haraga cusub », « waxaad hesahy »…), 6 autres messages légitimes, 10 arnaques (« koodhak », « akonkaaga », « abaalmarn », « khidmd », « si qald ah »…).

| Mode | Faux positifs paiement (10) | Faux positifs autres (6) | Arnaques détectées (10) |
|---|---|---|---|
| rules_only | 0.0 % | 0.0 % | 70.0 % |
| ml_only | 0.0 % | 0.0 % | 80.0 % |
| hybrid | 0.0 % | 0.0 % | 80.0 % |

Avant la tolérance aux fautes (même découpage, mode hybride) : 3 faux positifs paiement sur 10, 0 sur 6 pour les autres messages, 6 arnaques sur 10 détectées ; un faux « reçu » avec fautes (« si qald ah… dib ii so celi ») était même pris pour une notification légitime.


## Jeu de contrôle « notification + mot d'urgence » (SYNTHÉTIQUE, jamais vu à l'entraînement)

14 messages écrits **avant** la correction « l'urgence seule ne bloque plus une notification » (`synthetic/urgent_notice_holdout.py`) : 8 notifications légitimes portant « Urgent: », « Degdeg: », « عاجل », « immédiatement » ou « hadda », sans aucune demande ; 6 fausses notifications où l'urgence accompagne une demande (renvoi, code, lien, appel, frais).

| Mode | Faux positifs (8 légitimes) | Arnaques détectées (6) |
|---|---|---|
| rules_only | 0.0 % | 83.3 % |
| ml_only | 50.0 % | 100.0 % |
| hybrid | 0.0 % | 100.0 % |

Avant la correction (mode hybride) : 5 faux positifs sur 8, 5 arnaques sur 6. Échecs restants au moment de cette correction : « dépôt de 5 000 FDJ effectué » (corrigé ensuite, voir la section « dépôt ») et une fausse notification arabe avec « رسوم » (frais) sans lien ni numéro.


## Jeu de contrôle « dépôt » en français (SYNTHÉTIQUE, jamais vu à l'entraînement)

14 messages écrits **avant** la correction de « dépôt de » (`synthetic/depot_holdout.py`) : 8 usages légitimes (reçu de dépôt, dossier, colis, plainte, tontine) et 6 arnaques au « dépôt » exigé (emploi, gain, prêt, colis, visa, compte).

| Mode | Faux positifs (8 légitimes) | Arnaques détectées (6) |
|---|---|---|
| rules_only | 0.0 % | 66.7 % |
| ml_only | 0.0 % | 100.0 % |
| hybrid | 0.0 % | 100.0 % |

Avant la correction (mode hybride) : 1 faux positif sur 8, 6 arnaques sur 6.


## Jeu de contrôle « frais pour débloquer l'argent » (SYNTHÉTIQUE, surtout en arabe, jamais vu à l'entraînement)

13 messages écrits **avant** la règle `release_fee` (`synthetic/release_fee_holdout.py`) : 6 messages légitimes qui parlent de frais ou de paiement (frais de transfert sur un reçu, frais de retrait, factures, frais d'inscription) et 7 fausses notifications qui exigent des frais pour « libérer » l'argent (5 en arabe dont 1 en arabizi, 1 en anglais, 1 en somali).

| Mode | Faux positifs (6 légitimes) | Arnaques détectées (7) |
|---|---|---|
| rules_only | 0.0 % | 85.7 % |
| ml_only | 16.7 % | 28.6 % |
| hybrid | 16.7 % | 85.7 % |

Avant la règle (mode hybride) : 2 faux positifs sur 6, 1 arnaque sur 7. Échecs restants, **non corrigés** : l'arnaque en arabizi (« idfa3 … rusum », mots absents du lexique) ; un retrait légitime « تم سحب » classé en risque élevé car « سحب » (tirage au sort) est dans le lexique des gains ; un reçu avec « رسوم التحويل » (frais de transfert) en risque moyen. Le retrait « تم سحب » a été corrigé ensuite (section « سحب »).


## Jeu de contrôle « سحب » : retrait ou tirage au sort ? (SYNTHÉTIQUE, arabe, jamais vu à l'entraînement)

11 messages écrits **avant** la correction du lexique des gains (`synthetic/draw_withdrawal_holdout.py`) : 6 messages légitimes sur des **retraits** (reçus, frais de retrait, plafond, discussion) et 5 arnaques au **tirage au sort**.

| Mode | Faux positifs (6 légitimes) | Arnaques détectées (5) |
|---|---|---|
| rules_only | 0.0 % | 100.0 % |
| ml_only | 16.7 % | 100.0 % |
| hybrid | 0.0 % | 100.0 % |

Avant la correction (mode hybride) : 5 faux positifs sur 6, 5 arnaques sur 5.


## Lecture critique

- Les scores élevés viennent en grande partie du caractère **régulier** du corpus synthétique : mêmes marques fictives, mêmes domaines réservés (`.test`, `.example`, `.invalid`), mêmes structures de phrase. Sur de vrais SMS, il faut s'attendre à des chiffres **nettement plus bas**, surtout en somali et en arabizi.
- Le jeu adversarial est petit (30 messages) : un message = 3 à 5 points de pourcentage.
- **Correction des faux positifs somali (20/12)** : les notifications de paiement légitimes en somali sortaient en « risque moyen » (score 0,40-0,43) car le modèle associe « numéro + montant » aux arnaques, et le seul gabarit de ce type est dans le jeu de test. Correction **par règle explicable**, sans ajout de données calquées sur l'échec ni changement de seuil : un message qui a la forme d'une notification de transaction (montant + « waxaad heshay / haraaga cusub / vous avez reçu / الرصيد »…) et **aucun** signal d'arnaque (lien, demande de code, d'appel ou de renvoi, frais, urgence, menace, gain, contournement…) est plafonné à 0,30. Le gain est vérifié sur un jeu de contrôle écrit avant la correction (section ci-dessus). Risque : une fausse notification **sans aucune demande** reste en risque faible — elle ne demande rien, mais l'utilisateur doit toujours vérifier son solde dans l'application.
- **Tolérance aux fautes en somali (20/12)** : pour les seules entrées somali des lexiques, les lettres doublées sont réduites des deux côtés (« soo »/« so », « haraaga »/« haraga ») puis chaque mot d'au moins 5 lettres accepte **une** modification (lettre ajoutée, manquante, remplacée ou deux lettres inversées), jamais sur la première lettre. Les mots courts doivent correspondre exactement (« hadda » ≠ « haddii »). Risque : rapprochements de sens erronés (ex. « xirnaan » « sera fermé » rattaché à la menace « xiran ») ; à faire relire par un locuteur natif.
- **Urgence et notifications (20/12)** : un mot d'urgence seul n'empêche plus de reconnaître une notification de transaction (les opérateurs et les utilisateurs écrivent « Urgent: » ; « hadda » signifie aussi « solde actuel »). L'urgence reste un signal d'arnaque dès qu'il y a une demande. Le faux positif « Urgent: SahalPay… » du jeu de test était **connu** avant la correction : le gain est mesuré sur un jeu de contrôle écrit avant, pas sur ce message.
- **« Dépôt de » en français (20/12)** : reste compté comme frais à avancer, **sauf** s'il se lit comme un reçu (« effectué », « crédité », « enregistré », « reçu », « réussi », « confirmé » dans la même phrase, ou « j'ai fait le dépôt »), et jamais pour « dépôt de garantie ». Le cas d'origine venait du jeu de contrôle précédent : le gain est mesuré sur un nouveau jeu écrit avant la correction.
- **Frais pour débloquer de l'argent (20/12)** : nouveau trait `release_fee` = frais demandés + but « libérer / débloquer / activer / recevoir » (لتحرير، لفك، لاستلام، to unlock, si loo furo…) + une somme annoncée (formule de reçu, gain, ou au moins deux montants). Plancher de risque 0,72. Mesuré sur un jeu de contrôle écrit avant.
- **« سحب » en arabe (21/12)** : le mot seul (retrait **ou** tirage) ne compte plus comme gain ; seules les formes de tirage comptent (« في سحب », « في السحب », « السحب الشهري/الأسبوعي/السنوي », « السحب على », « سحب الجوائز », « سحب اليانصيب »). Mesuré sur un jeu de contrôle écrit avant.
- Transparence : deux corrections ont été faites après une première évaluation — un bug de distance d'édition (inversion de lettres « dcahs », trouvé par un test unitaire) et une variante orthographique somali (« ku guuleystay », vue en démonstration). Aucun seuil ni poids n'a été réglé sur le jeu de test.
- Prochaine étape indispensable : collecter, avec l'ANC et les opérateurs, un jeu de **vrais signalements anonymisés**, le faire annoter par des locuteurs natifs, et ré-évaluer.

Latence moyenne (hybride, CPU) : 12.78 ms par message. Durée totale de l'évaluation : 41.3 s.

