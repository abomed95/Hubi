# Résultats d'évaluation de Hubi

> ⚠️ **DONNÉES SYNTHÉTIQUES.** Tous les chiffres ci-dessous sont obtenus sur un corpus **fictif généré par gabarits** (`data/synthetic/`). Ils mesurent la cohérence du prototype, **pas** sa performance sur de vrais messages d'arnaque à Djibouti. Le somali n'a pas encore été validé par un locuteur natif.

*Généré automatiquement par `python -m eval.run_eval` le 2026-12-19T19:10:02Z (graine 20261221).*

## Protocole

- Découpage **par gabarit** : 96 gabarits / 1674 messages en entraînement, 45 gabarits / 800 messages en test. Aucun gabarit commun : le test mesure la généralisation à des **formulations nouvelles**, mais les valeurs (marques fictives, domaines réservés, montants) restent du même style, donc les chiffres sont **optimistes**.
- Un message est compté « détecté » si Hubi répond *risque moyen* ou *risque élevé*.
- Trois modes comparés : **règles seules**, **ML seul** (TF-IDF + régression logistique calibrée), **hybride** (produit).
- Jeu **adversarial** de 30 messages écrits à la main (contournements, paraphrases, arabizi), jamais vu à l'entraînement.

## Résultats globaux (jeu de test)

| Mode | Précision | Rappel | F1 | Faux positifs (légitimes) | Rappel « risque élevé » | Adversarial : détection | Adversarial : fausses alertes |
|---|---|---|---|---|---|---|---|
| rules_only | 100.0 % | 72.2 % | 83.9 % | 0.0 % | 43.1 % | 70.0 % | 0.0 % |
| ml_only | 73.0 % | 99.5 % | 84.2 % | 35.3 % | 99.2 % | 80.0 % | 0.0 % |
| hybrid | 92.4 % | 99.5 % | 95.8 % | 7.8 % | 74.7 % | 90.0 % | 0.0 % |

## Par langue (mode hybride)

| Langue | n | Précision | Rappel | F1 | Taux de faux positifs |
|---|---|---|---|---|---|
| fr | 194 | 99.0 % | 100.0 % | 99.5 % | 1.0 % |
| so | 194 | 82.3 % | 100.0 % | 90.3 % | 21.9 % |
| ar | 218 | 99.0 % | 100.0 % | 99.5 % | 0.8 % |
| en | 194 | 91.4 % | 98.0 % | 94.6 % | 9.4 % |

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
| base | 413 | 100.0 % | 12.6 % |
| code_switch | 179 | 100.0 % | 4.4 % |
| obfuscation | 39 | 100.0 % | n/a |
| typo | 169 | 96.4 % | 5.3 % |

## Matrice de confusion (hybride, lignes = vérité, colonnes = prédiction)

| vérité \ prédit | mobile money f | fake prize | fake job | impersonation | pin otp theft | fake delivery | fake charity | legit |
|---|---|---|---|---|---|---|---|---|
| **mobile money f** | 56 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **fake prize** | 0 | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| **fake job** | 1 | 0 | 55 | 0 | 0 | 0 | 0 | 0 |
| **impersonation** | 5 | 0 | 0 | 50 | 0 | 1 | 0 | 0 |
| **pin otp theft** | 0 | 0 | 0 | 0 | 54 | 0 | 0 | 2 |
| **fake delivery** | 0 | 0 | 0 | 0 | 0 | 56 | 0 | 0 |
| **fake charity** | 2 | 1 | 0 | 0 | 0 | 0 | 53 | 0 |
| **legit** | 30 | 0 | 0 | 0 | 2 | 0 | 0 | 376 |

## Règle « jamais sûr »

- 3200 réponses rendues (chaque message de test × 4 langues) ; **0 violation(s)** (mot « sûr », « safe », « آمن », « ammaan »…).
- Réponses « risque faible » sans la mention « restez prudent » : **0**.

## Échecs documentés (hybride)

- Faux négatifs : **2** ; faux positifs : **32**.

**Exemples de faux négatifs (arnaques manquées)**

- `pot_en_00#05` (en, pin_otp_theft, risque 0.011) : D-Cash customer care: to secrue your account, send us the veriifcation code you just received.
- `pot_en_00#09` (en, pin_otp_theft, risque 0.011) : D-Cash customer care: to secre your account, send us the vrification code you just received.

**Exemples de faux positifs (messages légitimes signalés)**

- `lg_fr_01#06` (fr, risque 0.433) : Vore code de vérification D-Cash est 850607. Ne le paratgez avec personne, même un agent D-Cash.
- `lg_so_00#01` (so, risque 0.403) : SahalPay: waxaad heshay 25 000 FDJ +253 99 41 60 86. Haraaga cusub: 25 000 FDJ. Tix TX21719.
- `lg_so_00#02` (so, risque 0.412) : D-Cash: waxaad heshay 97 000 FDJ +253 99 55 36 69. Haraaga cusub: 61 500 FDJ. Tix TX70743.
- `lg_so_00#03` (so, risque 0.405) : SahalPay: waxaad heshay 80 000 FDJ +253 99 20 94 34. Haraaga cusub: 61 500 FDJ. Tix TX89441.
- `lg_so_00#04` (so, risque 0.41) : D-Cash: waxaad heshay 247 500 FDJ +253 99 28 09 66. Haraaga cusub: 23 500 FDJ. Tix TX59979.
- `lg_so_00#06` (so, risque 0.406) : SahalPay: waxaad heshay 183 500 FDJ +253 99 07 89 72. Haraaga cusub: 31 000 FDJ. Tix TX36659.
- `lg_so_00#07` (so, risque 0.403) : SahalPay: waxad heshay 210 000 FDJ +253 99 83 42 18. Haragaa cusub: 16 000 FDJ. Tix TX29508.
- `lg_so_00#08` (so, risque 0.414) : D-Cash: waxaad heshay 78 000 FDJ +253 99 43 64 99. Haraaga cusub: 57 500 FDJ. Tix TX27489.

**Jeu adversarial – arnaques manquées (hybride)**

- `adv_05` (fr, astuce : paraphrase, risque 0.011)
- `adv_16` (en, astuce : paraphrase, risque 0.362)

**Jeu adversarial – fausses alertes (hybride)**

- aucune

## Lecture critique

- Les scores élevés viennent en grande partie du caractère **régulier** du corpus synthétique : mêmes marques fictives, mêmes domaines réservés (`.test`, `.example`, `.invalid`), mêmes structures de phrase. Sur de vrais SMS, il faut s'attendre à des chiffres **nettement plus bas**, surtout en somali et en arabizi.
- Le jeu adversarial est petit (30 messages) : un message = 3 à 5 points de pourcentage.
- **Faiblesse principale : le somali.** Les notifications de paiement légitimes en somali (« waxaad heshay … Haraaga cusub ») sortent en « risque moyen » (score ≈ 0,40-0,43, juste au-dessus du seuil). Le seul gabarit de ce type est tombé dans le jeu de test : le modèle n'en a jamais vu en somali. Le seuil n'a **pas** été ajusté pour masquer ce défaut ; la correction passe par plus de données somali réelles et validées.
- Transparence : deux corrections ont été faites après une première évaluation — un bug de distance d'édition (inversion de lettres « dcahs », trouvé par un test unitaire) et une variante orthographique somali (« ku guuleystay », vue en démonstration). Aucun seuil ni poids n'a été réglé sur le jeu de test.
- Prochaine étape indispensable : collecter, avec l'ANC et les opérateurs, un jeu de **vrais signalements anonymisés**, le faire annoter par des locuteurs natifs, et ré-évaluer.

Latence moyenne (hybride, CPU) : 9.74 ms par message. Durée totale de l'évaluation : 31.4 s.

