# Contenus à faire valider par des locuteurs natifs (`needs_native_review`)

Les textes suivants ont été rédigés par un auteur **non natif**. Ils doivent être relus avant toute utilisation réelle.

| Contenu | Fichier | Langue |
|---|---|---|
| 22 gabarits d'arnaques + 12 gabarits légitimes | `synthetic/templates.py` (export : `data/synthetic/so_templates_needs_native_review_SYNTHETIQUE.csv`) | somali |
| 5 gabarits arabizi (3 arnaques, 2 légitimes) | `synthetic/templates.py` (`script="latin"`) | arabe en lettres latines |
| Messages adversariaux somali et arabizi | `synthetic/adversarial.py` | so, arabizi |
| Notifications de paiement somali (jeu de contrôle) et formules de reçu/solde (`TRANSACTION`) | `synthetic/payment_holdout.py`, `hubi/core/lexicon.py` | so |
| Lexiques (urgence, code, gain, menace…) | `hubi/core/lexicon.py` | so, ar |
| Jeu de contrôle « notification + urgence » (« Degdeg: », « hadda ») | `synthetic/urgent_notice_holdout.py` | so |
| Jeu de contrôle « fautes de frappe » (26 messages) et choix des fautes jugées plausibles | `synthetic/somali_typo_holdout.py` | so |
| Texte d'amorçage de l'identification de langue | `hubi/core/language_id.py` (`SEED`) | so, arabizi |
| Réponses de Hubi (niveaux, raisons, actions, messages système) | `hubi/core/explain.py` | so, ar |
| Messages du bot (aide, confidentialité) | `hubi/adapters/telegram_bot.py` | so, ar |

Dans le corpus (`data/synthetic/hubi_corpus_SYNTHETIQUE.jsonl`), chaque ligne somali ou arabizi porte
`"needs_native_review": true` (686 messages).

**Grille de relecture proposée** : (1) le sens est-il exact ? (2) la formulation est-elle naturelle pour un habitant
de Djibouti ? (3) l'orthographe est-elle la plus courante ? (4) y a-t-il des variantes fréquentes à ajouter au lexique, et les fautes du jeu de contrôle sont-elles réalistes ?
(5) la réponse de Hubi est-elle compréhensible par une personne peu scolarisée ?
