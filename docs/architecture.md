# Architecture technique de Hubi

## 1. Vue d'ensemble

Hubi est un service Python 3.11+ sans GPU, qui fonctionne **entièrement hors ligne**. Un seul pipeline sert tous les
canaux (simulateur, Telegram, WhatsApp, ligne de commande).

```
            ┌───────────────┐  ┌───────────────┐  ┌───────────────┐  ┌─────────────┐
 Canaux     │ Simulateur    │  │ Bot Telegram  │  │ Webhook       │  │ CLI         │
            │ Streamlit     │  │ (polling)     │  │ WhatsApp      │  │ python -m   │
            └──────┬────────┘  └──────┬────────┘  └──────┬────────┘  └─────┬───────┘
                   └──────────────────┴─────────┬────────┴─────────────────┘
                                                ▼
 Entrées    texte / lien ──────────────► hubi.core.pipeline.analyze_text
            capture ──► adapters/ocr ──► analyze_image (OCR optionnel)
            vocal   ──► adapters/asr ──► analyze_voice (ASR optionnel)
                                                ▼
 Cœur       normalize ► language_id ► features ► classifier ► explain ► (llm optionnel)
                                                ▼
 Sorties    réponse dans la langue de l'utilisateur      radar/store (SQLite, anonymisé)
                                                                ▼
                                                app/radar_dashboard (ANC) + export CSV
```

## 2. Modules du cœur (`hubi/core/`)

| Module | Rôle | Points clés |
|---|---|---|
| `normalize.py` | Trois vues du texte : `clean`, `skeleton`, liste des contournements | NFKC ; suppression des caractères invisibles ; homoglyphes cyrilliques/grecs ; liens « désamorcés » (`hxxp`, `[.]`, `(dot)`) ; lettres espacées (`c o d e`, `P.I.N`) ; leetspeak dans les mots (`cl1quez`) sans toucher aux références (`TX4821`) ni à l'arabizi (`3ndak`) ; arabe : suppression des voyelles brèves et du tatweel, unification des alifs. |
| `language_id.py` | fr / so / ar / en + arabizi | Part de lettres arabes ; mots-outils par langue ; profils de trigrammes ; mots arabizi avec chiffres (`3`, `7`, `9`) ; drapeau d'alternance de langues. Langue par défaut : français. |
| `features.py` | 27 traits binaires **avec preuves** | URL (raccourcisseur, TLD suspect, IP/punycode, `http`, **domaine imitant une marque** par jetons + distance d'édition de Damerau). Lexiques **somali tolérants aux fautes** : lettres doublées réduites (« soo »/« so ») puis une modification permise par mot de 5 lettres ou plus, jamais sur la première lettre, numéros +253 et étrangers, urgence, mention/**demande** de code (PIN/OTP), **mention protectrice** (« ne le partagez jamais »), gain, frais à avancer, emploi, institution + menace, menace sur le compte, colis, aide/don, « transfert par erreur », incitation au clic, code USSD, contournement, **frais pour « débloquer » une somme annoncée** (`release_fee`, plancher 0,72), **notification de transaction** (montant + formule de reçu/solde sans aucun signal d'arnaque — un mot d'urgence seul n'en est pas un — : risque plafonné à 0,30). Score de règles pondéré dans [0, 1]. |
| `classifier.py` | Classifieur hybride calibré | TF-IDF caractères (`char_wb` 2-5) + mots (1-2) + traits binaires ; régression logistique multinomiale (8 classes) ; calibration sigmoïde avec plis **groupés par gabarit**. Risque = 0,6 × P(arnaque) + 0,4 × score des règles, bonus d'accord, **planchers** pour les motifs quasi certains. Seuils : élevé ≥ 0,70 ; moyen ≥ 0,40. Mode « règles seules » si scikit-learn est absent. |
| `explain.py` | Réponses dans 4 langues | Niveau, résumé, type probable, 2 à 4 raisons concrètes (avec le domaine ou le mot déclencheur), action recommandée par catégorie, avertissement. Détecteur de formulations « sûr » interdites. Messages système (accueil, OCR/ASR indisponibles…). |
| `privacy.py` | Anonymisation | Expurgation des téléphones (+253 et autres), e-mails, IBAN, longues suites de chiffres ; normalisation de domaine ; arrondi de l'horodatage à l'heure. |
| `pipeline.py` | Orchestration | `analyze_text`, `analyze_image`, `analyze_voice` : ne lèvent jamais d'exception sur une mauvaise entrée ; enregistrement radar optionnel. |
| `llm.py` | Reformulation optionnelle | Désactivée par défaut ; n'envoie que l'explication générée ; garde-fous (niveau conservé, pas de « sûr ») ; repli sur le gabarit. |
| `lexicon.py` | Lexiques | Mots-clés par langue (forme « squelette »), raccourcisseurs, TLD suspects, marques protégées et domaines officiels. |

## 3. Catégories

`mobile_money_fraud` (fraude au paiement mobile), `fake_prize` (faux gain/loterie), `fake_job` (fausse offre d'emploi),
`impersonation` (usurpation d'institution ou d'entreprise), `pin_otp_theft` (vol de PIN/OTP), `fake_delivery`
(faux colis/douane), `fake_charity` (fausse aide ou faux don), `legit`.

## 4. Pourquoi un modèle hybride

| Approche | Force | Faiblesse (mesurée, données synthétiques) |
|---|---|---|
| Règles seules | Explicables, 0 % de faux positifs | Rappel 74 % : ratent les formulations nouvelles |
| ML seul | Rappel 99,5 % | 18 % de faux positifs sur les messages légitimes difficiles |
| **Hybride** | F1 99,6 %, 0,2 % de faux positifs sur le test | Chiffres synthétiques optimistes ; échecs restants sur les jeux de contrôle |

Le modèle est **petit** (quelques Mo), s'entraîne en ~20 s sur CPU et répond en ~10 ms par message : il tourne sur un
serveur modeste ou un ordinateur portable, sans dépendance à un service en ligne.

## 5. Radar (`hubi/radar/`)

- `store.py` : table SQLite `events(ts_hour, day, category, lang, channel, level, score, domain, synthetic, redacted_text)`.
  `redacted_text` reste vide sauf option explicite `HUBI_STORE_REDACTED_TEXT=1`.
- Agrégats exposés uniquement pour les groupes d'**au moins 3** signalements (`MIN_GROUP`) : par jour et catégorie,
  par langue, par canal, domaines les plus signalés, tendances 7 jours / 7 jours précédents, export CSV.
- `demo_data.py` : 45 jours d'événements **SYNTHÉTIQUES** (graine 253, tendance « faux emploi » en hausse, pic « fausse aide »).
- Passage à l'échelle : remplacer SQLite par PostgreSQL ; les requêtes d'agrégation sont du SQL standard.

## 6. Entraînement, données et évaluation

- `synthetic/templates.py` : 141 gabarits (7 catégories × 4 langues + arabizi, et 50 gabarits légitimes difficiles).
- `synthetic/build_corpus.py` : 2 474 messages (graine 20261221) avec fautes de frappe, alternance de langues et
  contournements ; `synthetic/adversarial.py` : 30 messages écrits à la main, jamais utilisés pour l'entraînement.
- `eval/run_eval.py` : découpage par gabarit, trois modes, métriques par langue/catégorie/variation, matrice de
  confusion, jeu adversarial, règle « jamais sûr ».

## 7. Canaux

- **Simulateur** (`app/chat_simulator.py`) : démonstration hors ligne, exemples prêts, choix de la langue, téléversement
  de capture ou de note vocale, détails techniques optionnels.
- **Telegram** (`hubi/adapters/telegram_bot.py`) : python-telegram-bot 22, *long polling*, langue mémorisée par
  utilisateur, commandes `/langue`, `/aide`, `/confidentialite`. Journalisation sans contenu de message.
- **WhatsApp** (`hubi/adapters/whatsapp_webhook.py`) : FastAPI, vérification Meta, signature HMAC `X-Hub-Signature-256`,
  envoi par l'API Graph. **Squelette non testé avec Meta.**

## 8. Choix techniques

| Besoin | Choix | Alternative écartée |
|---|---|---|
| Hors ligne, CPU | scikit-learn | Transformeur multilingue : plus lourd, téléchargement, peu de somali |
| Explications fiables | Gabarits relus | Génération libre par LLM : risque d'hallucination et de « c'est sûr » |
| Démo sans compte | Streamlit | Application mobile : hors délai |
| Stockage | SQLite | Serveur de base de données : inutile pour le prototype |
