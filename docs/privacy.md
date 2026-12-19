# Confidentialité et protection des données

## 1. Principes

1. **Minimisation** : Hubi analyse le message en mémoire pour répondre, puis l'oublie.
2. **Aucune conservation du message brut** : ni dans le radar, ni dans les journaux.
3. **Agrégats seulement** : le tableau de bord et l'export n'affichent que des groupes d'au moins **3** signalements.
4. **Pas d'identifiant** : aucun numéro de téléphone, identifiant Telegram/WhatsApp ou adresse IP n'est stocké dans le radar.
5. **Hors ligne par défaut** : aucune donnée n'est envoyée à un service tiers dans la configuration par défaut.

## 2. Données traitées

| Donnée | Où | Durée | Stockée ? |
|---|---|---|---|
| Texte du message, capture, note vocale | mémoire du processus | le temps de l'analyse (< 1 s pour un texte) | **Non** |
| Fichier audio temporaire (si ASR activé) | fichier temporaire | supprimé immédiatement après transcription | **Non** |
| Catégorie, langue, canal, niveau, score arrondi | radar SQLite | à définir avec l'ANC | Oui |
| Horodatage | radar SQLite | idem | Oui, **arrondi à l'heure** |
| Domaine suspect | radar SQLite | idem | Oui, **domaine enregistré** uniquement (`dcash-verif.test`, sans chemin ni paramètres) |
| Texte expurgé | radar SQLite | idem | **Non par défaut** ; seulement si `HUBI_STORE_REDACTED_TEXT=1` |

## 3. Expurgation (`hubi/core/privacy.py`)

Si l'option texte expurgé est activée, avant tout stockage :

| Élément | Remplacement |
|---|---|
| Téléphones +253 / 00253 / 77 xx xx xx et numéros internationaux | `[TEL]` |
| Adresses e-mail | `[EMAIL]` |
| IBAN | `[IBAN]` |
| Suites de 6 chiffres ou plus (cartes, comptes, codes) | `[NUM]` |

Limite : les **noms de personnes** et adresses postales ne sont pas détectés automatiquement ; c'est pourquoi l'option
est désactivée par défaut.

## 4. Canaux tiers

- **Telegram / WhatsApp** : ces plateformes voient les messages échangés avec le bot, selon leurs propres conditions.
  Hubi ne journalise pas le contenu (les journaux HTTP qui contiennent le jeton Telegram sont réduits au niveau WARNING).
- **Couche LLM (optionnelle)** : désactivée par défaut. Si elle est activée, seule l'**explication générée par Hubi**
  (sans le message de l'utilisateur) est envoyée à l'API Anthropic. Un contrat de traitement et une analyse d'impact
  sont nécessaires avant activation en production.

## 5. Base légale — à valider avec l'ANC

Le prototype n'a pas fait l'objet d'une analyse juridique. Avant tout déploiement, il faut valider avec l'ANC et les
autorités compétentes de Djibouti :

- le **fondement juridique** du traitement (mission d'intérêt public de cybersécurité, consentement de l'utilisateur
  qui soumet un message, ou autre) au regard du droit djiboutien applicable aux données personnelles et aux
  communications électroniques ;
- la **durée de conservation** des événements du radar (proposition : 24 mois pour les agrégats, purge des événements
  unitaires au-delà de 90 jours) ;
- l'**information des utilisateurs** (commande `/confidentialite`, mention dans le message d'accueil) ;
- les **destinataires** des exports (ANC, opérateurs, forces de l'ordre) et leurs conditions d'accès ;
- l'**hébergement** (sur le territoire national de préférence) et le chiffrement au repos ;
- le cas des messages transférés qui contiennent des données de **tiers** (expéditeur de l'arnaque).

## 6. Vérification

Les tests `tests/test_radar.py` vérifient qu'après un signalement contenant un numéro et un lien :
la colonne `redacted_text` est vide, le numéro et le texte n'apparaissent nulle part dans la ligne stockée, le domaine
est normalisé, l'heure est arrondie, et les groupes de moins de 3 signalements n'apparaissent ni dans les agrégats ni
dans l'export CSV.
