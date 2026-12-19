# Modèle de menace — arnaques ciblant les habitants de Djibouti

> Ce document décrit des **scénarios types** d'arnaques par message. Il ne contient aucune statistique réelle :
> les volumes et tendances devront être établis avec l'ANC, les opérateurs et les forces de l'ordre à partir de
> signalements réels. Les exemples sont **fictifs**.

## 1. Contexte

- Usage massif du **téléphone mobile** et des **services de paiement mobile** pour les transferts, le commerce et
  l'envoi d'argent à la famille ; forte circulation de messages sur **WhatsApp**, **Telegram** et par **SMS**.
- **Plurilinguisme** : somali, afar, arabe, français, et alternance fréquente entre ces langues dans un même message ;
  l'arabe est souvent écrit en lettres latines (« arabizi »).
- Les filtres anti-spam génériques sont surtout entraînés sur l'anglais : les messages en somali ou en arabizi passent
  plus facilement.
- Les fraudeurs exploitent la **confiance** dans les marques locales (opérateur, banque, poste) et dans les
  **institutions** (police, douane, ministères, ANC).

## 2. Acteurs et objectifs

| Acteur | Objectif | Moyens |
|---|---|---|
| Fraudeur isolé | Argent rapide | SMS en masse, faux numéro « par erreur », faux gain |
| Réseau organisé | Prise de contrôle de comptes de paiement mobile | Vol de code OTP / PIN par ingénierie sociale, faux agents |
| Réseau transfrontalier | Escroquerie à l'avance de frais | Fausses offres d'emploi à l'étranger, faux visas |
| Opportuniste | Profiter d'une crise (inondation, épidémie) | Fausses collectes de dons, fausse aide publique |

## 3. Scénarios couverts par Hubi

| Catégorie | Scénario type (fictif) | Signaux détectés par Hubi |
|---|---|---|
| Fraude au paiement mobile | « Je vous ai envoyé 15 000 FDJ par erreur, renvoyez-les » | transfert par erreur, numéro inconnu ou étranger, urgence |
| Vol de PIN / OTP | « Agent D-Cash : transmettez-moi le code reçu par SMS » | demande de code secret, faux service client, menace sur le compte |
| Faux gain / loterie | « Vous avez gagné, payez 2 000 FDJ de frais » | promesse de gain, frais à avancer, lien raccourci |
| Fausse offre d'emploi | « Chauffeur à Dubaï, visa offert, frais de dossier » | emploi trop beau, frais, numéro étranger |
| Usurpation d'institution | « La Douane : amende, payez immédiatement » | institution + menace, lien imitant une marque, urgence |
| Faux colis / douane | « Colis bloqué, réglez les frais ici » | colis inattendu, frais, lien suspect |
| Fausse aide / faux don | « Programme d'aide : inscrivez-vous avec votre PIN » | aide par message, demande de PIN, frais |

Techniques de **contournement** prises en compte : lettres espacées (`c o d e`), caractères invisibles, homoglyphes,
leetspeak (`cl1quez`), liens désamorcés (`hxxp`, `[.]`), alternance de langues, fautes de frappe volontaires.

## 4. Ce que Hubi ne couvre pas (encore)

- Arnaques **vocales en direct** (appel téléphonique d'un faux agent) : Hubi n'analyse que des messages.
- Arnaques **sentimentales** ou à long terme, où aucun message isolé n'est suspect.
- Hameçonnage par **site web** sans message (Hubi analyse le lien, pas le contenu de la page).
- Langue **afar** : non prise en charge dans le prototype.
- Paraphrases très éloignées des modèles connus (voir les échecs dans `docs/results.md`).

## 5. Menaces contre Hubi lui-même

| Menace | Mesure dans le prototype | À renforcer |
|---|---|---|
| Contournement des filtres (obfuscation) | Normalisation + trait « contournement » | Mise à jour continue des lexiques à partir du radar |
| Empoisonnement du radar (faux signalements massifs) | Agrégats ≥ 3, score stocké | Limitation de débit par utilisateur, détection d'anomalies |
| Fuite de données personnelles | Message brut jamais stocké, expurgation | Audit, chiffrement au repos, durée de conservation |
| Usurpation de Hubi (faux bot) | — | Compte officiel vérifié, communication de l'ANC |
| Fausse réassurance (« c'est sûr ») | Règle « jamais sûr » testée | Messages de prudence systématiques |
| Abus de la couche LLM | Désactivée par défaut, n'envoie pas le message utilisateur, garde-fous | Contrat de traitement de données si activée |

## 6. Rôle du radar pour l'ANC

Le radar transforme des vérifications individuelles en **renseignement de menace national**, sans surveiller les personnes :

1. **Détection précoce** des campagnes : hausse soudaine d'une catégorie (ex. fausse aide après une inondation),
   d'une langue ou d'un canal.
2. **Liste de domaines suspects** normalisés (avec date de dernière observation) à transmettre aux registres, aux
   opérateurs et aux navigateurs pour blocage.
3. **Ciblage de la sensibilisation** : langue et canal les plus touchés → campagnes d'information en somali,
   arabe ou français, sur WhatsApp ou à la radio.
4. **Indicateurs** pour les rapports publics de l'ANC (agrégats seulement, groupes ≥ 3).
5. **Boucle d'amélioration** : les catégories et domaines émergents alimentent les lexiques et le réentraînement.

Le radar **ne contient pas** de message, de numéro de téléphone ou d'identifiant d'utilisateur (voir `docs/privacy.md`).
