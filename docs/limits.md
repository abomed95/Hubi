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
- Variantes orthographiques et fautes de frappe : depuis le 20/12, les lexiques somali tolèrent les voyelles longues
  écrites simples et **une** faute par mot de 5 lettres ou plus (jamais sur la première lettre). Limites : deux fautes
  dans le même mot, une faute sur la première lettre ou dans un mot court (« wac », « dir », « pin ») ne sont pas
  reconnues ; des rapprochements de sens erronés sont possibles (ex. « xirnaan », « sera fermé », rattaché à la menace
  « xiran ») ; formes possessives absentes du lexique (« pinkaaga ») toujours manquées. Gain mesuré sur un jeu de
  contrôle écrit par le même auteur que la règle : **probablement optimiste**.
- C'est encore la langue où Hubi fait le plus de **faux positifs** : 1,0 % sur les messages légitimes du jeu de test
  (21,9 % avant la correction des notifications de paiement, 5,2 % avant la tolérance aux fautes, 1,0 % avant la
  correction « Urgent: »). Aujourd'hui 0 % sur le jeu de test synthétique, ce qui ne garantit rien sur de vrais SMS.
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
  (« dictez-moi les 6 chiffres que vous allez recevoir », « read me the one-time code », et en arabizi
  « ab3atli el code elli wsolek », dont le verbe « ab3atli » n'est pas dans le lexique — score 0,38 pour un seuil de 0,40).
- Une **fausse notification de paiement qui ne demande rien** (ni lien, ni code, ni appel, ni renvoi) est classée
  « risque faible » : elle n'a pas d'action dangereuse à empêcher, mais l'utilisateur doit vérifier son solde dans
  l'application. Si le fraudeur ajoute une demande dans un **second message**, c'est ce second message qui sera signalé.
  Depuis le 20/12, cela vaut aussi pour une fausse notification qui porte seulement un mot d'urgence (« Urgent: »).
- Fausses notifications exigeant des **frais pour « débloquer »** l'argent : détectées depuis le 20/12 si le message
  contient un mot de but (« لتحرير », « لفك », « to unlock », « pour débloquer », « si loo furo »…). Une formulation
  sans ce mot, ou en **arabizi** (« idfa3 … rusum »), passe encore.
- Arabe : depuis le 21/12, « سحب » seul (retrait) ne compte plus comme gain ; seules les formes de tirage comptent.
  Limite : « مشكلة في سحب الفلوس » (« problème pour retirer l'argent ») garde l'indice « gain » (« في سحب »), sans
  effet sur le niveau dans le jeu de contrôle ; un tirage formulé autrement (« أنت الرابح ») perd l'indice. Un reçu
  mentionnant « رسوم التحويل » (frais de transfert) peut encore sortir en risque moyen.
  Le lexique arabe des frais (« دفع », « مبلغ ») est trop large. À corriger avec un jeu de contrôle dédié.
- Message OTP français avec fautes (« Ne le paratgez avec personne ») : la mention protectrice n'est pas reconnue et
  le score oscille autour du seuil (0,39-0,43) selon le ré-entraînement.
- « Dépôt de » en français : traité comme un reçu seulement si un mot de confirmation suit dans la même phrase
  (« effectué », « crédité »…) ou si « j'ai fait le dépôt » précède. Risque : une arnaque qui écrit « dépôt de 3 000 FDJ
  confirmé, envoyez le code » perd l'indice « frais », mais reste signalée par la demande de code. Inversement, un reçu
  formulé autrement (« dépôt de 3 jours gratuit ») garde l'indice « frais » (sans effet sur le niveau dans le jeu de
  contrôle).
- Arnaques sans signal textuel (appel vocal, relation de confiance construite sur des semaines).
- Hubi n'ouvre pas les liens : un site d'hameçonnage hébergé sur un domaine d'apparence banale n'est jugé que sur son adresse.
- « Risque faible » ne veut **jamais** dire « sûr ».

## 5. Faux positifs

- Notifications de paiement somali avec fautes de frappe, rappels d'opérateur avec bonus, messages familiaux qui
  demandent de l'argent : cas difficiles, documentés dans `docs/results.md`.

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
