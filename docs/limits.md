# Limites connues de Hubi (prototype, décembre 2026)

Ces limites sont écrites **noir sur blanc** pour le jury et pour tout futur utilisateur.

## 1. Corpus synthétique

- Le modèle est entraîné et évalué **uniquement sur des données fictives** générées par gabarits
  (`data/synthetic/*_SYNTHETIQUE*`). Les chiffres de `docs/results.md` ne sont **pas** des performances réelles.
- Les marques (D-Cash, SahalPay, DjibTel…), domaines (`.test`, `.example`, `.invalid`) et numéros (`+253 99…`, `+999…`)
  sont fictifs : sur de vrais messages, le vocabulaire, les marques et les liens seront différents.
- Prochaine étape indispensable : un jeu de **vrais signalements anonymisés**, annotés par des locuteurs natifs.

## 2. Somali : langue peu dotée

- Les gabarits, lexiques, explications et messages en somali ont été écrits par un **non-natif** : ils sont marqués
  `needs_native_review` (voir `docs/native_review.md` et `data/synthetic/so_templates_needs_native_review_SYNTHETIQUE.csv`).
- Variantes orthographiques nombreuses (« guuleysatay / guuleystay ») : le lexique ne les couvre pas toutes.
- C'est la langue où Hubi fait le plus de **faux positifs** (21,9 % sur les messages légitimes du jeu de test,
  essentiellement des notifications de paiement).
- L'**afar** n'est pas pris en charge.

## 3. Reconnaissance vocale faible

- Le module faster-whisper est prêt mais **n'a pas été testé avec un vrai modèle** dans ce prototype (aucun
  téléchargement au lancement). La reconnaissance du somali par les modèles Whisper publics est connue pour être faible.
- Hubi affiche toujours le **texte compris** pour que l'utilisateur vérifie, et dégrade proprement (message clair
  dans sa langue, ou en somali/arabe/français si la langue est inconnue).
- OCR : vérifié en français ; pas de paquet tesseract somali installé (le somali utilise l'alphabet latin, la
  reconnaissance reste correcte pour un texte net) ; l'arabe dépend de la qualité de la capture.
- Réponse vocale : hors périmètre.

## 4. Faux négatifs possibles

- Une arnaque **paraphrasée** loin des modèles connus peut passer : exemples manqués dans le jeu adversarial
  (« dictez-moi les 6 chiffres que vous allez recevoir », « read me the one-time code »).
- Arnaques sans signal textuel (appel vocal, relation de confiance construite sur des semaines).
- Hubi n'ouvre pas les liens : un site d'hameçonnage hébergé sur un domaine d'apparence banale n'est jugé que sur son adresse.
- « Risque faible » ne veut **jamais** dire « sûr ».

## 5. Faux positifs

- Notifications de paiement légitimes en somali, rappels d'opérateur avec bonus, messages familiaux qui demandent
  de l'argent : cas difficiles, documentés dans `docs/results.md`.

## 6. Technique

- Le webhook WhatsApp est un **squelette** : testé avec un client de test local, **pas avec Meta** ; le téléchargement
  des images et audios WhatsApp n'est pas implémenté.
- Le bot Telegram a été testé hors ligne (construction, logique) ; un test réel nécessite un jeton.
- Radar en SQLite, monoposte : à migrer vers PostgreSQL et à protéger (authentification du tableau de bord) avant production.
- Pas de limitation de débit ni de protection contre l'empoisonnement du radar.
- La liste des domaines **officiels** des vraies marques djiboutiennes est à compléter et valider avec l'ANC.

## 7. Validation nécessaire

| Élément | Par qui |
|---|---|
| Textes somali (gabarits, lexique, réponses) | Locuteurs natifs, idéalement linguistes |
| Textes arabes et arabizi | Locuteurs natifs du dialecte local |
| Base légale, durée de conservation | ANC, juristes |
| Liste des marques et domaines officiels | ANC, opérateurs, banques |
| Performances réelles | Évaluation sur signalements réels anonymisés |
