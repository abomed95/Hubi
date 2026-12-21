# Hubi 🛡️ — « vérifie » en somali

**Vérificateur d'arnaques pour les habitants de Djibouti** et **radar national des arnaques** pour l'ANC.
Prototype présenté au *Concours national d'innovation en cybersécurité* de l'ANC (décembre 2026).

L'utilisateur transfère un SMS, un lien, une capture d'écran ou une note vocale suspects. Hubi répond **dans sa langue**
(somali, arabe, français, anglais ; l'arabe écrit en lettres latines est reconnu) :

```
🔴 RISQUE ÉLEVÉ
Ce message présente des signes forts d'arnaque.
Type probable : vol de code PIN / OTP

Pourquoi :
• Le message vous demande un code secret (PIN/OTP). Aucun service légitime ne le demande.
• Le texte est déguisé (lettres espacées, caractères cachés) pour tromper les filtres.
• Le style du message ressemble à des arnaques connues (vol de code PIN / OTP).

À faire : Ne partagez jamais votre code PIN ou OTP, même avec un « agent ». Supprimez le message.
```

Hubi ne dit **jamais** qu'un message est « sûr » : au mieux, *« aucun signal d'arnaque détecté, restez prudent »*.
Chaque vérification alimente, de façon **anonymisée** (jamais le message), un tableau de bord national pour l'ANC.

> ⚠️ **Données SYNTHÉTIQUES.** Aucune donnée réelle n'était disponible : le modèle est entraîné et évalué sur un corpus
> **fictif** généré par script (`data/synthetic/*_SYNTHETIQUE*`). Les chiffres ne sont **pas** des performances en conditions
> réelles. Les textes en **somali** ont été rédigés par un non-natif : **validation par un locuteur natif nécessaire**
> (fichiers marqués `needs_native_review`).

---

## Installation en 3 commandes

```bash
git clone https://github.com/abomed95/Hubi.git && cd Hubi
python3 -m pip install -r requirements.txt        # Python 3.11+, CPU, aucun GPU
make demo                                          # ou : python -m hubi demo
```

Ouvrez ensuite **http://localhost:8501** : simulateur de chat, **hors ligne, sans jeton Telegram**.
Au premier lancement, le modèle s'entraîne localement sur le corpus synthétique (~20 s), puis il est mis en cache dans `models/`.
Aucun téléchargement n'est nécessaire au lancement.

## Commandes utiles

| Commande | Effet |
|---|---|
| `make demo` / `python -m hubi demo` | Simulateur de chat Streamlit (port 8501) |
| `make chat` / `python -m hubi chat` | Même chose dans le terminal (si Streamlit absent) |
| `python -m hubi check "texte"` (`--json`) | Analyse d'un message en ligne de commande |
| `make dashboard` / `python -m hubi dashboard` | Radar national pour l'ANC (port 8502) — données de démo SYNTHÉTIQUES si la base est vide |
| `make test` / `pytest` | 49 tests |
| `make eval` / `python -m hubi eval` | Évaluation → `metrics.json` + `docs/results.md` |
| `make corpus` | Régénère le corpus synthétique (graine fixe) |
| `python -m hubi seed-radar --reset` | Recharge les données de démo du radar |
| `python -m hubi export-radar --out radar.csv` | Export CSV agrégé (groupes ≥ 3) |
| `make telegram` | Bot Telegram (jeton requis, voir ci-dessous) |
| `make whatsapp` | Webhook WhatsApp Cloud API (squelette non testé en réel) |
| `make pdfs` / `bash scripts/build_pdfs.sh` | Génère les PDF techniques dans `docs/pdf/` |

## Bot Telegram

1. Dans Telegram, parlez à **@BotFather** → `/newbot` → copiez le jeton.
2. `cp .env.example .env` puis renseignez `TELEGRAM_BOT_TOKEN=...` (le fichier `.env` n'est jamais versionné).
3. `make telegram`. Dans Telegram : `/start`, puis transférez un message suspect, une capture ou une note vocale.
   Commandes : `/langue so|ar|fr|en|auto`, `/aide`, `/confidentialite`.

Le bot fonctionne en *long polling* (aucun serveur public nécessaire). Le contenu des messages n'est jamais journalisé.

## Modules optionnels

```bash
python3 -m pip install -r requirements-optional.txt
```

| Module | Activation | Sans le module |
|---|---|---|
| OCR des captures (pytesseract) | binaire `tesseract` + langues `fra`, `ara`, `eng` (`som` si disponible) | message clair : « copiez-collez le texte » dans la langue de l'utilisateur |
| Reconnaissance vocale (faster-whisper) | `ffmpeg` + `HUBI_WHISPER_MODEL=/chemin/vers/un/modèle/local` | message clair, en somali, arabe et français si la langue est inconnue |
| Reformulation par LLM (Claude) | `HUBI_LLM=1` + `ANTHROPIC_API_KEY` | explications par gabarits (comportement par défaut) |

La couche LLM ne reçoit **que l'explication générée par Hubi**, jamais le message de l'utilisateur ; toute sortie qui
dirait « sûr » ou perdrait le niveau de risque est rejetée au profit du gabarit.

## Comment ça marche

```
texte / capture (OCR) / note vocale (ASR)
        │
        ▼
normalisation ─► langue (fr/so/ar/en + arabizi) ─► traits (URL imitant une marque, raccourcisseur,
(contournements:      script + mots-outils           PIN/OTP demandé, urgence, frais à payer, faux gain,
 lettres espacées,    + trigrammes                    emploi, usurpation, colis, aide, numéros étrangers…)
 caractères cachés,                                           │
 leet, hxxp, [.])                                             ▼
                              classifieur hybride : règles + TF-IDF caractères/mots + régression logistique calibrée
                                                              │
                                                              ▼
                           explication par gabarits (4 langues) ─► [reformulation LLM optionnelle]
                                                              │
                                                              ▼
                     radar : catégorie, langue, canal, heure arrondie, score, domaine — jamais le message
```

Détails : [`docs/architecture.md`](docs/architecture.md).

## Résultats (corpus SYNTHÉTIQUE, découpage par gabarit)

| Mode | Précision | Rappel | F1 | Faux positifs | Adversarial (30 messages) |
|---|---|---|---|---|---|
| Règles seules | 100 % | 74,2 % | 85,2 % | 0,0 % | 70 % |
| ML seul | 84,2 % | 99,5 % | 91,2 % | 17,9 % | 80 % |
| **Hybride (Hubi)** | **99,7 %** | **99,5 %** | **99,6 %** | **0,2 %** | **85 %** |

Règle « jamais sûr » : 0 violation sur 3 200 réponses rendues. Les faux positifs en somali sont passés de 21,9 % à
5,2 % (correction des notifications de paiement, 20/12) puis à 1,0 % (tolérance aux fautes de frappe en somali) et à 0 % (l'urgence seule ne bloque plus une notification,
20/12) — 0 % sur ce corpus synthétique ne veut **pas** dire 0 % en conditions réelles.
Jeux de contrôle écrits avant chaque correction : notifications de paiement 0/14 faux positifs et 9/9 arnaques
détectées ; somali avec fautes 0/16 faux positifs (avant : 3/16) et 8/10 arnaques détectées (avant : 6/10) ;
notifications avec mot d'urgence 0/8 faux positif (avant : 5/8) et 6/6 arnaques détectées (avant : 5/6) ;
« dépôt » en français 0/8 faux positif (avant : 1/8) et 6/6 arnaques au dépôt exigé détectées (inchangé) ;
« frais pour débloquer l'argent » (surtout en arabe) 6/7 arnaques détectées (avant : 1/7), 1/6 faux positif (avant : 2/6) ;
« سحب » (retrait ou tirage) 0/6 faux positif (avant : 5/6) et 5/5 arnaques au tirage détectées (inchangé). Le faux positif somali est à 0 %, mais un message OTP français avec fautes, déjà fragile, est repassé
juste au-dessus du seuil (0,402) après le dernier ré-entraînement.
Analyse complète et échecs : [`docs/results.md`](docs/results.md) · [`metrics.json`](metrics.json).

## Documentation

- [`docs/architecture.md`](docs/architecture.md) — architecture technique
- [`docs/threat_model.md`](docs/threat_model.md) — arnaques ciblant Djibouti, rôle du radar pour l'ANC
- [`docs/privacy.md`](docs/privacy.md) — anonymisation, données conservées, base légale à valider
- [`docs/results.md`](docs/results.md) — évaluation détaillée
- [`docs/limits.md`](docs/limits.md) — limites connues
- [`docs/native_review.md`](docs/native_review.md) — contenus à faire valider par des locuteurs natifs
- [`docs/demo_script.md`](docs/demo_script.md) — script de la vidéo (≤ 5 min)
- [`docs/pdf/`](docs/pdf/) — documents techniques PDF pour le jury
- [`DECISIONS.md`](DECISIONS.md) · [`STATUS.md`](STATUS.md) · [`RAPPORT_FINAL.md`](RAPPORT_FINAL.md)

## Structure

```
hubi/core/        normalize, language_id, features, classifier, explain, privacy, pipeline, llm, lexicon
hubi/adapters/    telegram_bot, whatsapp_webhook, ocr, asr
hubi/radar/       store (SQLite anonymisé), demo_data (SYNTHÉTIQUE)
app/              chat_simulator.py, radar_dashboard.py (Streamlit)
synthetic/        templates, adversarial, build_corpus
eval/             run_eval.py
tests/            pytest
data/synthetic/   corpus SYNTHÉTIQUE (jsonl), statistiques, gabarits somali à valider
docs/             documentation, PDF, captures fictives de démo
```

## Éthique et sécurité

Projet **purement défensif**. Les exemples d'arnaques sont génériques, sans vrai numéro, vrai lien ni vrai nom de
personne (domaines réservés `.example`, `.test`, `.invalid`), et aucun kit d'hameçonnage n'est fourni.
Aucun secret dans le dépôt : seul `.env.example` est versionné.
