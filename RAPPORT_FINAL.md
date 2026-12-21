# Rapport final — Hubi (prototype, 19 décembre 2026)

Échéance du concours : lundi 21 décembre 2026, 23h59 (heure de Djibouti). Branche : `anc-contest`
(même historique sur `claude/ecstatic-keller-3zfv04`).

> ⚠️ Tous les chiffres sont obtenus sur des **données SYNTHÉTIQUES** : ce ne sont pas des performances réelles.
> Le somali doit être **validé par un locuteur natif**.

## 1. Définition de « terminé » — vérification

| Critère | État | Preuve |
|---|---|---|
| `pytest` passe | ✅ 49 tests verts (1 test OCR réel ignoré automatiquement si tesseract absent) | `python -m pytest -q` |
| `make demo` tourne hors ligne | ✅ vérifié sur un clone neuf (Streamlit répond sur le port 8501, aucun téléchargement) | `make demo` |
| Tableau de bord radar avec données de démo SYNTHÉTIQUES | ✅ vérifié dans Chromium (1 041 arnaques agrégées, 15 domaines, tendances, export CSV) | `make dashboard` |
| `metrics.json` existe | ✅ | `metrics.json`, `docs/results.md` |
| PDF générés | ✅ 4 PDF de 128 à 221 Ko (< 10 Mo) | `docs/pdf/`, `bash scripts/build_pdfs.sh` |

## 2. Ce qui marche

- **Pipeline texte complet** : normalisation (lettres espacées, caractères invisibles, homoglyphes, leetspeak, liens
  désamorcés) → identification de langue fr/so/ar/en + arabizi → 26 traits explicables → classifieur hybride calibré
  → réponse en 4 langues (niveau, 2 à 4 raisons, action) → radar anonymisé.
- **Règle « jamais sûr »** : 0 violation sur 3 200 réponses rendues (800 messages de test × 4 langues).
- **Simulateur de chat** Streamlit hors ligne avec exemples, choix de langue, téléversement de capture / note vocale.
- **Radar ANC** : SQLite anonymisé, agrégats ≥ 3, par jour/catégorie/langue/canal, domaines, tendances, alerte de
  hausse, export CSV ; données de démo synthétiques (graine 253).
- **Bot Telegram** : complet (texte, photo, vocal, `/langue`, `/aide`, `/confidentialite`), testé hors ligne.
- **OCR** : chemin réel vérifié avec tesseract 5 (fra/ara/eng) sur des captures fictives (`docs/demo_assets/`).
- **Dégradation propre** : pas de scikit-learn → règles seules ; pas d'OCR/ASR → message clair dans la langue de
  l'utilisateur (ou en somali/arabe/français) ; pas de clé LLM → gabarits.
- **Corpus SYNTHÉTIQUE** : 2 474 messages, 141 gabarits, 4 langues + arabizi, 50 gabarits légitimes difficiles,
  fautes, alternance de langues, contournements ; 30 messages adversariaux écrits à la main.

## 3. Ce qui est partiel

| Élément | État |
|---|---|
| Reconnaissance vocale | Code faster-whisper prêt ; **non testé avec un vrai modèle** (aucun téléchargement au lancement). Somali faible par nature. |
| WhatsApp | Squelette FastAPI (vérification Meta, signature HMAC, réponse texte) testé localement ; **non testé avec Meta** ; médias non téléchargés. |
| Telegram en conditions réelles | Nécessite un jeton ; non lancé contre les serveurs Telegram dans ce prototype. |
| OCR somali | Pas de paquet tesseract `som` installé ; le somali passe par les modèles latins. |
| Couche LLM | Implémentée et protégée (désactivée par défaut) ; non appelée pendant les tests (pas de clé). |
| Contenus somali/arabizi | Rédigés par un non-natif : `needs_native_review`. |
| Afar | Non pris en charge. |

## 4. Chiffres obtenus (corpus SYNTHÉTIQUE, découpage par gabarit : 96 gabarits / 1 674 messages en entraînement, 45 / 800 en test)

| Mode | Précision | Rappel | F1 | Faux positifs (légitimes) | Adversarial : détection | Adversarial : fausses alertes |
|---|---|---|---|---|---|---|
| Règles seules | 100,0 % | 74,2 % | 85,2 % | 0,0 % | 70 % | 0 % |
| ML seul | 84,2 % | 99,5 % | 91,2 % | 17,9 % | 80 % | 0 % |
| **Hybride (Hubi)** | **99,7 %** | **99,5 %** | **99,6 %** | **0,2 %** | **85 %** | **0 %** |

Par langue (hybride) : F1 fr 99,5 % · ar 100 % · en 99,0 % · **so 100 % (faux positifs 0 %)**.
Bonne catégorie sur les arnaques détectées : 97,7 %. Latence : ~10 ms par message sur CPU.
Échecs : 2 faux négatifs et 1 faux positif (OTP français avec fautes, 0,402) sur 800 messages de test ; 3 messages adversariaux manqués
(« dictez-moi les 6 chiffres », « read me the one-time code », arabizi « ab3atli el code »). Détails : `docs/results.md`.

**Correctif du 20/12 (faux positifs somali sur les notifications de paiement)** : faux positifs somali 21,9 % → 5,2 %,
hybride 7,8 % → 1,7 %, F1 95,8 % → 98,9 %, rappel inchangé. Jeu de contrôle « notifications » écrit avant la
correction (23 messages) : faux positifs 3/14 → 0/14, arnaques déguisées détectées 9/9 → 9/9. Contrepartie mesurée :
adversarial 90 % → 85 % (un message arabizi déjà limite, 0,406 → 0,394, traits identiques ; voir `DECISIONS.md` n° 21).

**Tolérance aux fautes de frappe en somali (20/12)** : les entrées somali des lexiques acceptent les voyelles longues
écrites simples et une faute par mot de 5 lettres ou plus (jamais sur la première lettre). Jeu de contrôle de 26
messages somali avec fautes écrit **avant** la modification : faux positifs 3/16 → 0/16, arnaques détectées 6/10 → 8/10.
Jeu de test : faux positifs somali 5,2 % → 1,0 %, hybride 1,7 % → 0,2 %. Les faux positifs OTP avec fautes en français
et en arabe sont aussi passés sous le seuil, mais **seulement par effet du ré-entraînement** (scores 0,43 et 0,40
auparavant, toujours proches du seuil) : à considérer comme fragiles. Biais : les fautes du jeu de contrôle ont été
écrites par le même auteur que la règle, ce gain est donc probablement optimiste.

**Urgence et notifications (20/12)** : un mot d'urgence seul (« Urgent: », « Degdeg: », « عاجل », « hadda ») ne
bloque plus la reconnaissance d'une notification de transaction ; il compte toujours dès qu'une demande est présente.
Jeu de contrôle de 14 messages écrit avant : faux positifs 5/8 → 1/8, arnaques détectées 5/6 → 5/6. Jeu de test :
dernier faux positif supprimé (il était **connu** avant la correction ; le gain est mesuré sur le jeu de contrôle).
Échec restant du jeu de contrôle à ce moment : une fausse notification arabe aux frais sans lien ni numéro (0,38),
corrigée ensuite (voir ci-dessous).

**« Dépôt de » en français (20/12)** : reste un indice de frais à avancer (« faites un dépôt de garantie »), sauf s'il
se lit comme un reçu (« effectué », « crédité », « enregistré », « reçu », « réussi », « confirmé » dans la même phrase,
ou « j'ai fait le dépôt »). Jeu de contrôle de 14 messages écrit avant : faux positifs 1/8 → 0/8, arnaques au dépôt
exigé 6/6 → 6/6 ; jeu de test inchangé.

**Frais pour « débloquer » de l'argent (20/12)** : nouveau trait `release_fee` (frais demandés + but « libérer,
débloquer, activer, recevoir » — لتحرير، لفك، لاستلام، to unlock, si loo furo — + somme annoncée), plancher de risque
0,72 et explication dédiée dans les 4 langues. Jeu de contrôle de 13 messages (surtout en arabe) écrit avant : arnaques
détectées 1/7 → 6/7 ; faux positifs 2/6 → 2/6. Restent **non corrigés** : l'arnaque en arabizi (« idfa3 … rusum »),
un retrait légitime « تم سحب » classé en risque élevé (« سحب » = « tirage au sort » dans le lexique des gains) et un
reçu avec « رسوم التحويل » en risque moyen. **Régression** : le message OTP français avec fautes `lg_fr_01#06`, déjà
signalé comme fragile, repasse à 0,402 après ré-entraînement (aucun nouveau trait actif) ; non corrigé pour ne pas
régler Hubi sur le jeu de test.

**« سحب » en arabe (21/12)** : le mot seul signifie aussi « retrait » ; il ne compte plus comme gain, seules les formes
de tirage au sort comptent (« في السحب », « السحب الشهري », « السحب على »…). Jeu de contrôle de 11 messages écrit avant :
faux positifs 5/6 → 0/6, arnaques au tirage 5/5 → 5/5 ; jeu « frais pour débloquer » 2/6 → 1/6 faux positif ; jeu de test
inchangé. Reste : un reçu avec « رسوم التحويل » (frais de transfert) en risque moyen.

## 5. Commandes exactes

```bash
python3 -m pip install -r requirements.txt     # dépendances (Python 3.11+)
python -m pytest -q                            # tests
make demo                                      # simulateur hors ligne  -> http://localhost:8501
make dashboard                                 # radar ANC              -> http://localhost:8502
python -m hubi check "texte suspect" --json    # analyse en ligne de commande
python -m hubi corpus                          # régénère le corpus SYNTHÉTIQUE (graine 20261221)
python -m hubi eval                            # metrics.json + docs/results.md (~30 s)
python -m hubi seed-radar --reset              # données de démo du radar
python -m hubi export-radar --out radar.csv    # export agrégé
TELEGRAM_BOT_TOKEN=xxx make telegram           # bot Telegram
bash scripts/build_pdfs.sh                     # PDF dans docs/pdf/
python scripts/make_demo_assets.py             # captures fictives pour la vidéo
```

## 6. Livrables pour le jury

- Dépôt avec instructions : `README.md`.
- Script vidéo ≤ 5 min : `docs/demo_script.md` (4 min 45 s).
- Documents PDF (4) : `docs/pdf/01_Hubi_dossier_technique.pdf`, `02_Hubi_menaces_radar_confidentialite.pdf`,
  `03_Hubi_evaluation_et_limites.pdf`, `04_Hubi_demonstration_et_decisions.pdf`.

## 7. Prochaines étapes recommandées

1. Faire relire tous les textes somali et arabizi par des locuteurs natifs (`docs/native_review.md`).
2. Collecter avec l'ANC et les opérateurs un jeu de **vrais signalements anonymisés**, l'annoter, ré-évaluer.
3. Valider la base légale et la durée de conservation du radar (`docs/privacy.md`).
4. Compléter la liste des marques et domaines officiels djiboutiens.
5. Lancer le bot Telegram avec un compte officiel, puis WhatsApp (compte Meta Business).
6. Tester un modèle de reconnaissance vocale adapté au somali.
