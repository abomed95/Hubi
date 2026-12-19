# Script de la vidéo de démonstration — Hubi (4 min 45 s)

**Format** : capture d'écran + voix off (français ; une phrase d'accroche en somali possible).
**Préparation** (avant d'enregistrer) :

```bash
python3 -m pip install -r requirements.txt
python -m hubi train                  # évite l'attente de 20 s pendant la vidéo
python -m hubi seed-radar --reset     # données de démo SYNTHÉTIQUES du radar
make demo                             # onglet 1 : http://localhost:8501
make dashboard                        # onglet 2 : http://localhost:8502
```

Tous les messages montrés sont **fictifs** (boutons « Exemples (SYNTHÉTIQUES) » du simulateur, captures de
`docs/demo_assets/`). Le dire à l'écran une fois (bandeau ou sous-titre).

| Temps | Écran | Voix off (proposition) |
|---|---|---|
| **0:00 – 0:25** | Titre « Hubi — vérifie avant de cliquer » ; téléphone qui reçoit un SMS « D-Cash : envoyez le code reçu… » | « À Djibouti, une arnaque commence souvent par un simple SMS : un faux agent de paiement mobile, un faux gain, une fausse offre d'emploi. Hubi — "vérifie" en somali — aide chacun à vérifier avant de cliquer ou de payer. » |
| **0:25 – 0:45** | Simulateur, message d'accueil en somali, arabe, français | « Hubi est un assistant qui répond dans la langue de l'utilisateur : somali, arabe, français ou anglais. Cette démonstration tourne entièrement hors ligne, sur un simple ordinateur. » |
| **0:45 – 1:20** | Bouton « 🇫🇷 Vol de code PIN » → réponse 🔴 | « Premier cas : un faux service client demande le code de confirmation. Hubi répond : risque élevé, vol de code PIN. Il explique pourquoi en mots simples et donne une seule consigne claire : ne partagez jamais votre code. » |
| **1:20 – 1:50** | Bouton « 🇸🇴 Faux gain (somali) » → réponse en somali | « Le même message en somali : la réponse arrive en somali. Les langues peu présentes dans les filtres anti-spam sont justement celles que visent les fraudeurs. » |
| **1:50 – 2:15** | Bouton « 🕵️ Contournement » (« c o d e P.I.N ») puis « 🔤 Arabizi » | « Les fraudeurs déguisent leurs messages : lettres espacées, caractères invisibles, arabe écrit en lettres latines. Hubi normalise le texte avant de l'analyser et signale le déguisement lui-même comme un indice. » |
| **2:15 – 2:40** | Bouton « ✅ Légitime : code OTP » → 🟢 | « Un vrai message de code, qui dit "ne le partagez avec personne" : risque faible. Mais Hubi ne dit jamais "c'est sûr" : seulement "aucun signal d'arnaque détecté, restez prudent". » |
| **2:40 – 3:05** | Téléverser `docs/demo_assets/sms_colis_SYNTHETIQUE.png` → texte compris + 🔴 | « On peut aussi envoyer une capture d'écran : Hubi lit le texte, l'affiche pour vérification, et repère le lien qui imite la poste. Pour les notes vocales, la reconnaissance du somali est encore faible : Hubi le dit clairement au lieu d'inventer. » |
| **3:05 – 3:50** | Onglet tableau de bord : bandeau SYNTHÉTIQUE, graphique par jour, langues, domaines, tendances, bouton export | « Chaque vérification alimente, de façon anonyme, un radar national pour l'ANC : type d'arnaque, langue, canal, heure arrondie et domaine suspect — jamais le message, jamais le numéro. Seuls les groupes d'au moins trois signalements sont affichés. L'ANC voit les campagnes émerger, ici une hausse des fausses offres d'emploi, obtient la liste des domaines à bloquer et peut exporter les agrégats. Ces données de démonstration sont synthétiques. » |
| **3:50 – 4:25** | `docs/results.md` (tableau des trois modes), puis `pytest` qui passe | « Nous avons évalué Hubi honnêtement : découpage par gabarit, jeu de messages piégés écrit à la main. Sur nos données synthétiques, le modèle hybride règles + apprentissage atteint un F1 de 99 % avec moins de 1 % de faux positifs, contre 85 et 91 % pour les règles seules ou le modèle seul. Nous montrons aussi nos échecs : trois messages piégés manqués, et un somali encore à faire valider par des locuteurs natifs. » |
| **4:25 – 4:45** | Diapo finale : « Prochaines étapes » | « Prochaines étapes : de vrais signalements anonymisés avec l'ANC et les opérateurs, la validation du somali par des locuteurs natifs, le lancement du bot Telegram et WhatsApp. Hubi : vérifie avant de cliquer. Hubi ka hor intaadan riixin. » |

**Durée totale : 4 min 45 s** (marge de 15 s sous la limite de 5 minutes).

### Conseils d'enregistrement

- Zoom navigateur à 125 % pour la lisibilité ; masquer la barre latérale de Streamlit pendant les réponses longues.
- Activer « Afficher les détails techniques » une seule fois (scores règles / ML) pour le public technique du jury.
- Phrase somali finale (« Hubi ka hor intaadan riixin » = « vérifie avant de cliquer ») : **à faire valider par un
  locuteur natif** avant l'enregistrement.
