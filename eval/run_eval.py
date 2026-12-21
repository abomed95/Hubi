"""Honest evaluation of Hubi on the SYNTHETIC corpus.

    python -m eval.run_eval          # writes metrics.json and docs/results.md

* split BY TEMPLATE: no template seen in training appears in the test set;
* three modes compared: rules only, ML only, hybrid (the product);
* precision / recall / F1, per language and per category, confusion matrix,
  false-positive rate on legitimate messages;
* hand-written adversarial set (evasion tricks, never used for training);
* "never safe" rule checked on every rendered answer, in 4 languages.

All figures are on SYNTHETIC data and are NOT real-world performance.
"""
from __future__ import annotations

import json
import random
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from hubi.core import explain
from hubi.core.classifier import SCAM_CATEGORIES, Engine, HubiClassifier
from synthetic.build_corpus import SEED, load_adversarial, load_corpus
from synthetic.payment_holdout import PAYMENT_HOLDOUT
from synthetic.somali_typo_holdout import SOMALI_TYPO_HOLDOUT
from synthetic.urgent_notice_holdout import URGENT_NOTICE_HOLDOUT
from synthetic.depot_holdout import DEPOT_HOLDOUT
from synthetic.release_fee_holdout import RELEASE_FEE_HOLDOUT
from synthetic.draw_withdrawal_holdout import DRAW_WITHDRAWAL_HOLDOUT

ROOT = Path(__file__).resolve().parents[1]
LABELS = SCAM_CATEGORIES + ["legit"]
MODES = ["rules_only", "ml_only", "hybrid"]


def split_by_template(rows: list[dict], test_share: float = 0.3, seed: int = SEED):
    rng = random.Random(seed)
    groups: dict[tuple, list[str]] = defaultdict(list)
    for tid in sorted({r["template_id"] for r in rows}):
        r0 = next(r for r in rows if r["template_id"] == tid)
        groups[(r0["label"], r0["lang"], r0["script"])].append(tid)
    test_t = set()
    for key, tids in sorted(groups.items()):
        tids = sorted(tids)
        rng.shuffle(tids)
        n = len(tids)
        k = 0 if n < 2 else max(1, round(test_share * n))
        test_t.update(tids[:k])
    train = [r for r in rows if r["template_id"] not in test_t]
    test = [r for r in rows if r["template_id"] in test_t]
    return train, test, sorted(test_t)


def prf(tp: int, fp: int, fn: int) -> dict:
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return {"precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4), "tp": tp, "fp": fp, "fn": fn}


def binary_metrics(items: list[dict]) -> dict:
    tp = sum(1 for x in items if x["y"] and x["pred_scam"])
    fp = sum(1 for x in items if not x["y"] and x["pred_scam"])
    fn = sum(1 for x in items if x["y"] and not x["pred_scam"])
    neg = sum(1 for x in items if not x["y"])
    out = prf(tp, fp, fn)
    out["n"] = len(items)
    out["false_positive_rate"] = round(fp / neg, 4) if neg else None
    out["high_risk_recall"] = round(sum(1 for x in items if x["y"] and x["level"] == "high")
                                    / max(1, sum(1 for x in items if x["y"])), 4)
    return out


def predict_all(engine: Engine, rows: list[dict], mode: str) -> list[dict]:
    out = []
    for r in rows:
        pred, feats = engine.predict(r["text"], mode=mode)
        out.append({**r, "y": int(r["is_scam"]), "pred_scam": int(pred.level != "low"), "level": pred.level,
                    "risk": pred.risk, "pred_cat": pred.category, "features": feats.active(),
                    "evidence": feats.evidence, "domain": feats.suspicious_domain,
                    "p_ml": pred.p_scam_ml})
    return out


def confusion(items: list[dict]) -> dict:
    m = {t: {p: 0 for p in LABELS} for t in LABELS}
    for x in items:
        m[x["label"]][x["pred_cat"] if x["pred_cat"] in LABELS else "legit"] += 1
    return m


def never_safe_check(items: list[dict]) -> dict:
    violations, checked, low_label_missing = [], 0, 0
    for x in items:
        for lang in explain.LANGS:
            reasons = explain.choose_reasons(x["level"], x["pred_cat"], x["features"], x["evidence"],
                                             x["domain"], ml_used=True, lang=lang)
            text = explain.render(x["level"], x["pred_cat"], reasons, lang)
            checked += 1
            if explain.contains_safe_claim(text, lang):
                violations.append({"id": x["id"], "lang": lang})
            if x["level"] == "low" and explain.LEVEL_SUMMARY["low"][lang] not in text:
                low_label_missing += 1
    return {"answers_checked": checked, "violations": len(violations), "examples": violations[:5],
            "low_answers_without_stay_careful": low_label_missing}


def evaluate() -> dict:
    t0 = time.time()
    rows = load_corpus()
    adv = load_adversarial()
    train, test, test_templates = split_by_template(rows)
    clf = HubiClassifier().fit([r["text"] for r in train], [r["label"] for r in train],
                               [r["template_id"] for r in train])
    engine = Engine(clf)
    train_s = time.time() - t0

    results = {"WARNING": "Données SYNTHÉTIQUES : ces chiffres ne mesurent PAS la performance en conditions réelles.",
               "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "seed": SEED,
               "split": {"method": "par gabarit (aucun gabarit commun entre entraînement et test)",
                         "n_train": len(train), "n_test": len(test),
                         "n_train_templates": len({r['template_id'] for r in train}),
                         "n_test_templates": len(test_templates)},
               "train_seconds": round(train_s, 1),
               "modes": {}}

    per_mode_items = {}
    for mode in MODES:
        t1 = time.time()
        items = predict_all(engine, test, mode)
        latency = (time.time() - t1) / max(1, len(items)) * 1000
        per_mode_items[mode] = items
        adv_items = predict_all(engine, adv, mode)
        m = {"binary": binary_metrics(items), "latency_ms_per_message": round(latency, 2)}
        m["by_lang"] = {l: binary_metrics([x for x in items if x["lang"] == l]) for l in explain.LANGS}
        m["by_category_recall"] = {}
        for c in SCAM_CATEGORIES:
            sub = [x for x in items if x["label"] == c]
            m["by_category_recall"][c] = {"n": len(sub),
                                          "detected": round(sum(x["pred_scam"] for x in sub) / max(1, len(sub)), 4),
                                          "category_correct": round(sum(x["pred_cat"] == c for x in sub) / max(1, len(sub)), 4)}
        legit = [x for x in items if x["label"] == "legit"]
        m["legit_false_positive_rate"] = round(sum(x["pred_scam"] for x in legit) / max(1, len(legit)), 4)
        m["by_variant"] = {v: binary_metrics([x for x in items if x["variant"] == v])
                           for v in sorted({x["variant"] for x in items})}
        scams = [x for x in items if x["y"] and x["pred_scam"]]
        m["category_accuracy_on_detected_scams"] = round(sum(x["pred_cat"] == x["label"] for x in scams)
                                                         / max(1, len(scams)), 4)
        adv_scam = [x for x in adv_items if x["y"]]
        adv_legit = [x for x in adv_items if not x["y"]]
        m["adversarial"] = {
            "n": len(adv_items),
            "scam_detection_rate": round(sum(x["pred_scam"] for x in adv_scam) / max(1, len(adv_scam)), 4),
            "legit_false_positive_rate": round(sum(x["pred_scam"] for x in adv_legit) / max(1, len(adv_legit)), 4),
            "missed": [{"id": x["id"], "trick": x["trick"], "lang": x["lang"], "risk": x["risk"]}
                       for x in adv_scam if not x["pred_scam"]],
            "false_alarms": [{"id": x["id"], "trick": x["trick"], "lang": x["lang"], "risk": x["risk"]}
                             for x in adv_legit if x["pred_scam"]],
        }
        pay = predict_all(engine, [dict(x, id=f"pay_{i:02d}", label="legit" if not x["is_scam"] else "scam",
                                        variant="", template_id="") for i, x in enumerate(PAYMENT_HOLDOUT)], mode)
        pay_legit = [x for x in pay if not x["y"]]
        pay_scam = [x for x in pay if x["y"]]
        m["payment_holdout"] = {
            "n_legit": len(pay_legit), "n_scam": len(pay_scam),
            "legit_false_positive_rate": round(sum(x["pred_scam"] for x in pay_legit) / max(1, len(pay_legit)), 4),
            "somali_legit_false_positive_rate": round(
                sum(x["pred_scam"] for x in pay_legit if x["lang"] == "so")
                / max(1, sum(1 for x in pay_legit if x["lang"] == "so")), 4),
            "scam_detection_rate": round(sum(x["pred_scam"] for x in pay_scam) / max(1, len(pay_scam)), 4),
            "false_alarms": [{"id": x["id"], "lang": x["lang"], "risk": x["risk"]} for x in pay_legit if x["pred_scam"]],
            "missed": [{"id": x["id"], "lang": x["lang"], "risk": x["risk"]} for x in pay_scam if not x["pred_scam"]],
        }
        typo = predict_all(engine, [dict(x, id=f"sot_{i:02d}", lang="so",
                                         label="legit" if not x["is_scam"] else "scam", variant="", template_id="")
                                    for i, x in enumerate(SOMALI_TYPO_HOLDOUT)], mode)
        groups = [x["group"] for x in SOMALI_TYPO_HOLDOUT]
        def _rate(g):
            sub = [p for p, gg in zip(typo, groups) if gg == g]
            return round(sum(p["pred_scam"] for p in sub) / max(1, len(sub)), 4), len(sub)
        m["somali_typo_holdout"] = {
            "legit_payment_false_positive_rate": _rate("legit_payment")[0], "n_legit_payment": _rate("legit_payment")[1],
            "legit_other_false_positive_rate": _rate("legit_other")[0], "n_legit_other": _rate("legit_other")[1],
            "scam_detection_rate": _rate("scam")[0], "n_scam": _rate("scam")[1],
            "false_alarms": [{"id": p["id"], "risk": p["risk"]} for p in typo if not p["y"] and p["pred_scam"]],
            "missed": [{"id": p["id"], "risk": p["risk"]} for p in typo if p["y"] and not p["pred_scam"]],
        }
        urg = predict_all(engine, [dict(x, id=f"urg_{i:02d}", label="legit" if not x["is_scam"] else "scam",
                                        variant="", template_id="") for i, x in enumerate(URGENT_NOTICE_HOLDOUT)], mode)
        urg_legit = [x for x in urg if not x["y"]]
        urg_scam = [x for x in urg if x["y"]]
        m["urgent_notice_holdout"] = {
            "n_legit": len(urg_legit), "n_scam": len(urg_scam),
            "legit_false_positive_rate": round(sum(x["pred_scam"] for x in urg_legit) / max(1, len(urg_legit)), 4),
            "scam_detection_rate": round(sum(x["pred_scam"] for x in urg_scam) / max(1, len(urg_scam)), 4),
            "false_alarms": [{"id": x["id"], "lang": x["lang"], "risk": x["risk"]} for x in urg_legit if x["pred_scam"]],
            "missed": [{"id": x["id"], "lang": x["lang"], "risk": x["risk"]} for x in urg_scam if not x["pred_scam"]],
        }
        dep = predict_all(engine, [dict(x, id=f"dep_{i:02d}", lang="fr", label="legit" if not x["is_scam"] else "scam",
                                        variant="", template_id="") for i, x in enumerate(DEPOT_HOLDOUT)], mode)
        dep_legit = [x for x in dep if not x["y"]]
        dep_scam = [x for x in dep if x["y"]]
        m["depot_holdout"] = {
            "n_legit": len(dep_legit), "n_scam": len(dep_scam),
            "legit_false_positive_rate": round(sum(x["pred_scam"] for x in dep_legit) / max(1, len(dep_legit)), 4),
            "scam_detection_rate": round(sum(x["pred_scam"] for x in dep_scam) / max(1, len(dep_scam)), 4),
            "false_alarms": [{"id": x["id"], "risk": x["risk"]} for x in dep_legit if x["pred_scam"]],
            "missed": [{"id": x["id"], "risk": x["risk"]} for x in dep_scam if not x["pred_scam"]],
        }
        rel = predict_all(engine, [dict(x, id=f"rel_{i:02d}", label="legit" if not x["is_scam"] else "scam",
                                        variant="", template_id="") for i, x in enumerate(RELEASE_FEE_HOLDOUT)], mode)
        rel_legit = [x for x in rel if not x["y"]]
        rel_scam = [x for x in rel if x["y"]]
        m["release_fee_holdout"] = {
            "n_legit": len(rel_legit), "n_scam": len(rel_scam),
            "legit_false_positive_rate": round(sum(x["pred_scam"] for x in rel_legit) / max(1, len(rel_legit)), 4),
            "scam_detection_rate": round(sum(x["pred_scam"] for x in rel_scam) / max(1, len(rel_scam)), 4),
            "false_alarms": [{"id": x["id"], "lang": x["lang"], "risk": x["risk"]} for x in rel_legit if x["pred_scam"]],
            "missed": [{"id": x["id"], "lang": x["lang"], "risk": x["risk"]} for x in rel_scam if not x["pred_scam"]],
        }
        drw = predict_all(engine, [dict(x, id=f"drw_{i:02d}", lang="ar", label="legit" if not x["is_scam"] else "scam",
                                        variant="", template_id="") for i, x in enumerate(DRAW_WITHDRAWAL_HOLDOUT)], mode)
        drw_legit = [x for x in drw if not x["y"]]
        drw_scam = [x for x in drw if x["y"]]
        m["draw_withdrawal_holdout"] = {
            "n_legit": len(drw_legit), "n_scam": len(drw_scam),
            "legit_false_positive_rate": round(sum(x["pred_scam"] for x in drw_legit) / max(1, len(drw_legit)), 4),
            "scam_detection_rate": round(sum(x["pred_scam"] for x in drw_scam) / max(1, len(drw_scam)), 4),
            "false_alarms": [{"id": x["id"], "risk": x["risk"]} for x in drw_legit if x["pred_scam"]],
            "missed": [{"id": x["id"], "risk": x["risk"]} for x in drw_scam if not x["pred_scam"]],
        }
        results["modes"][mode] = m

    hyb = per_mode_items["hybrid"]
    results["confusion_matrix_hybrid"] = {"labels": LABELS, "matrix": confusion(hyb)}
    results["never_safe_rule"] = never_safe_check(hyb)
    results["failures_hybrid"] = {
        "false_negatives": [{"id": x["id"], "lang": x["lang"], "label": x["label"], "risk": x["risk"],
                             "text": x["text"][:160]} for x in hyb if x["y"] and not x["pred_scam"]][:15],
        "false_positives": [{"id": x["id"], "lang": x["lang"], "risk": x["risk"], "text": x["text"][:160]}
                            for x in hyb if not x["y"] and x["pred_scam"]][:15],
        "n_false_negatives": sum(1 for x in hyb if x["y"] and not x["pred_scam"]),
        "n_false_positives": sum(1 for x in hyb if not x["y"] and x["pred_scam"]),
    }
    results["total_seconds"] = round(time.time() - t0, 1)
    return results


# ---------------------------------------------------------------- report
def _pct(x) -> str:
    return "n/a" if x is None else f"{100 * x:.1f} %"


def write_report(res: dict, path: Path) -> None:
    L = []
    a = L.append
    a("# Résultats d'évaluation de Hubi\n")
    a("> ⚠️ **DONNÉES SYNTHÉTIQUES.** Tous les chiffres ci-dessous sont obtenus sur un corpus **fictif généré par "
      "gabarits** (`data/synthetic/`). Ils mesurent la cohérence du prototype, **pas** sa performance sur de vrais "
      "messages d'arnaque à Djibouti. Le somali n'a pas encore été validé par un locuteur natif.\n")
    a(f"*Généré automatiquement par `python -m eval.run_eval` le {res['generated_at']} (graine {res['seed']}).*\n")
    s = res["split"]
    a("## Protocole\n")
    a(f"- Découpage **par gabarit** : {s['n_train_templates']} gabarits / {s['n_train']} messages en entraînement, "
      f"{s['n_test_templates']} gabarits / {s['n_test']} messages en test. Aucun gabarit commun : le test mesure la "
      "généralisation à des **formulations nouvelles**, mais les valeurs (marques fictives, domaines réservés, montants) "
      "restent du même style, donc les chiffres sont **optimistes**.")
    a("- Un message est compté « détecté » si Hubi répond *risque moyen* ou *risque élevé*.")
    a("- Trois modes comparés : **règles seules**, **ML seul** (TF-IDF + régression logistique calibrée), **hybride** (produit).")
    a("- Jeu **adversarial** de 30 messages écrits à la main (contournements, paraphrases, arabizi), jamais vu à l'entraînement.\n")
    a("## Résultats globaux (jeu de test)\n")
    a("| Mode | Précision | Rappel | F1 | Faux positifs (légitimes) | Rappel « risque élevé » | Adversarial : détection | Adversarial : fausses alertes |")
    a("|---|---|---|---|---|---|---|---|")
    for mode in MODES:
        m = res["modes"][mode]
        b = m["binary"]
        a(f"| {mode} | {_pct(b['precision'])} | {_pct(b['recall'])} | {_pct(b['f1'])} | "
          f"{_pct(m['legit_false_positive_rate'])} | {_pct(b['high_risk_recall'])} | "
          f"{_pct(m['adversarial']['scam_detection_rate'])} | {_pct(m['adversarial']['legit_false_positive_rate'])} |")
    h = res["modes"]["hybrid"]
    a("\n## Par langue (mode hybride)\n")
    a("| Langue | n | Précision | Rappel | F1 | Taux de faux positifs |")
    a("|---|---|---|---|---|---|")
    for l, b in h["by_lang"].items():
        a(f"| {l} | {b['n']} | {_pct(b['precision'])} | {_pct(b['recall'])} | {_pct(b['f1'])} | {_pct(b['false_positive_rate'])} |")
    a("\n## Par catégorie (mode hybride)\n")
    a("| Catégorie | n | Détecté | Bonne catégorie |")
    a("|---|---|---|---|")
    for c, v in h["by_category_recall"].items():
        a(f"| {c} | {v['n']} | {_pct(v['detected'])} | {_pct(v['category_correct'])} |")
    a(f"\nExactitude de la catégorie sur les arnaques détectées : **{_pct(h['category_accuracy_on_detected_scams'])}**.\n")
    a("## Par type de variation (mode hybride)\n")
    a("| Variation | n | Rappel | Taux de faux positifs |")
    a("|---|---|---|---|")
    for v, b in h["by_variant"].items():
        a(f"| {v} | {b['n']} | {_pct(b['recall'])} | {_pct(b['false_positive_rate'])} |")
    a("\n## Matrice de confusion (hybride, lignes = vérité, colonnes = prédiction)\n")
    cm = res["confusion_matrix_hybrid"]
    short = {c: c.replace("_", " ")[:14] for c in cm["labels"]}
    a("| vérité \\ prédit | " + " | ".join(short[c] for c in cm["labels"]) + " |")
    a("|---" * (len(cm["labels"]) + 1) + "|")
    for t in cm["labels"]:
        a(f"| **{short[t]}** | " + " | ".join(str(cm["matrix"][t][p]) for p in cm["labels"]) + " |")
    ns = res["never_safe_rule"]
    a("\n## Règle « jamais sûr »\n")
    a(f"- {ns['answers_checked']} réponses rendues (chaque message de test × 4 langues) ; "
      f"**{ns['violations']} violation(s)** (mot « sûr », « safe », « آمن », « ammaan »…).")
    a(f"- Réponses « risque faible » sans la mention « restez prudent » : **{ns['low_answers_without_stay_careful']}**.\n")
    a("## Échecs documentés (hybride)\n")
    f = res["failures_hybrid"]
    a(f"- Faux négatifs : **{f['n_false_negatives']}** ; faux positifs : **{f['n_false_positives']}**.\n")
    if f["false_negatives"]:
        a("**Exemples de faux négatifs (arnaques manquées)**\n")
        for x in f["false_negatives"][:8]:
            a(f"- `{x['id']}` ({x['lang']}, {x['label']}, risque {x['risk']}) : {x['text']}")
    if f["false_positives"]:
        a("\n**Exemples de faux positifs (messages légitimes signalés)**\n")
        for x in f["false_positives"][:8]:
            a(f"- `{x['id']}` ({x['lang']}, risque {x['risk']}) : {x['text']}")
    adv = h["adversarial"]
    a("\n**Jeu adversarial – arnaques manquées (hybride)**\n")
    a("\n".join(f"- `{x['id']}` ({x['lang']}, astuce : {x['trick']}, risque {x['risk']})" for x in adv["missed"]) or "- aucune")
    a("\n**Jeu adversarial – fausses alertes (hybride)**\n")
    a("\n".join(f"- `{x['id']}` ({x['lang']}, cas : {x['trick']}, risque {x['risk']})" for x in adv["false_alarms"]) or "- aucune")
    a("\n## Jeu de contrôle « notifications de paiement » (SYNTHÉTIQUE, jamais vu à l'entraînement)\n")
    a("23 messages écrits **avant** la correction des faux positifs somali (`synthetic/payment_holdout.py`) : 14 "
      "notifications légitimes aux formulations absentes des gabarits (envoi, dépôt, retrait, facture, solde) et 9 "
      "arnaques déguisées en notification (renvoi « par erreur », lien, code PIN, frais).\n")
    a("| Mode | Faux positifs (14 légitimes) | dont somali (8) | Arnaques détectées (9) |")
    a("|---|---|---|---|")
    for mode in MODES:
        ph = res["modes"][mode].get("payment_holdout")
        if ph:
            a(f"| {mode} | {_pct(ph['legit_false_positive_rate'])} | {_pct(ph['somali_legit_false_positive_rate'])} | "
              f"{_pct(ph['scam_detection_rate'])} |")
    a("\nAvant la correction (version du 19/12, mode hybride) : 3 faux positifs sur 14 (dont 1 somali, 2 autres "
      "somali à 0,38-0,42), 9 arnaques sur 9 détectées.\n")
    a("\n## Jeu de contrôle « fautes de frappe en somali » (SYNTHÉTIQUE, jamais vu à l'entraînement)\n")
    a("26 messages somali avec fautes, écrits **avant** l'ajout de la tolérance aux fautes "
      "(`synthetic/somali_typo_holdout.py`, `needs_native_review`) : 10 notifications de paiement légitimes "
      "(« waxad heshay », « haraga cusub », « waxaad hesahy »…), 6 autres messages légitimes, 10 arnaques "
      "(« koodhak », « akonkaaga », « abaalmarn », « khidmd », « si qald ah »…).\n")
    a("| Mode | Faux positifs paiement (10) | Faux positifs autres (6) | Arnaques détectées (10) |")
    a("|---|---|---|---|")
    for mode in MODES:
        st = res["modes"][mode].get("somali_typo_holdout")
        if st:
            a(f"| {mode} | {_pct(st['legit_payment_false_positive_rate'])} | "
              f"{_pct(st['legit_other_false_positive_rate'])} | {_pct(st['scam_detection_rate'])} |")
    a("\nAvant la tolérance aux fautes (même découpage, mode hybride) : 3 faux positifs paiement sur 10, 0 sur 6 pour "
      "les autres messages, 6 arnaques sur 10 détectées ; un faux « reçu » avec fautes (« si qald ah… dib ii so celi ») "
      "était même pris pour une notification légitime.\n")
    a("\n## Jeu de contrôle « notification + mot d'urgence » (SYNTHÉTIQUE, jamais vu à l'entraînement)\n")
    a("14 messages écrits **avant** la correction « l'urgence seule ne bloque plus une notification » "
      "(`synthetic/urgent_notice_holdout.py`) : 8 notifications légitimes portant « Urgent: », « Degdeg: », « عاجل », "
      "« immédiatement » ou « hadda », sans aucune demande ; 6 fausses notifications où l'urgence accompagne une "
      "demande (renvoi, code, lien, appel, frais).\n")
    a("| Mode | Faux positifs (8 légitimes) | Arnaques détectées (6) |")
    a("|---|---|---|")
    for mode in MODES:
        uh = res["modes"][mode].get("urgent_notice_holdout")
        if uh:
            a(f"| {mode} | {_pct(uh['legit_false_positive_rate'])} | {_pct(uh['scam_detection_rate'])} |")
    a("\nAvant la correction (mode hybride) : 5 faux positifs sur 8, 5 arnaques sur 6. Échecs restants au moment "
      "de cette correction : « dépôt de 5 000 FDJ effectué » (corrigé ensuite, voir la section « dépôt ») et une fausse "
      "notification arabe avec « رسوم » (frais) sans lien ni numéro.\n")
    a("\n## Jeu de contrôle « dépôt » en français (SYNTHÉTIQUE, jamais vu à l'entraînement)\n")
    a("14 messages écrits **avant** la correction de « dépôt de » (`synthetic/depot_holdout.py`) : 8 usages légitimes "
      "(reçu de dépôt, dossier, colis, plainte, tontine) et 6 arnaques au « dépôt » exigé (emploi, gain, prêt, colis, "
      "visa, compte).\n")
    a("| Mode | Faux positifs (8 légitimes) | Arnaques détectées (6) |")
    a("|---|---|---|")
    for mode in MODES:
        dh = res["modes"][mode].get("depot_holdout")
        if dh:
            a(f"| {mode} | {_pct(dh['legit_false_positive_rate'])} | {_pct(dh['scam_detection_rate'])} |")
    a("\nAvant la correction (mode hybride) : 1 faux positif sur 8, 6 arnaques sur 6.\n")
    a("\n## Jeu de contrôle « frais pour débloquer l'argent » (SYNTHÉTIQUE, surtout en arabe, jamais vu à l'entraînement)\n")
    a("13 messages écrits **avant** la règle `release_fee` (`synthetic/release_fee_holdout.py`) : 6 messages légitimes "
      "qui parlent de frais ou de paiement (frais de transfert sur un reçu, frais de retrait, factures, frais "
      "d'inscription) et 7 fausses notifications qui exigent des frais pour « libérer » l'argent (5 en arabe dont 1 en "
      "arabizi, 1 en anglais, 1 en somali).\n")
    a("| Mode | Faux positifs (6 légitimes) | Arnaques détectées (7) |")
    a("|---|---|---|")
    for mode in MODES:
        rh = res["modes"][mode].get("release_fee_holdout")
        if rh:
            a(f"| {mode} | {_pct(rh['legit_false_positive_rate'])} | {_pct(rh['scam_detection_rate'])} |")
    a("\nAvant la règle (mode hybride) : 2 faux positifs sur 6, 1 arnaque sur 7. Échecs restants, **non corrigés** : "
      "l'arnaque en arabizi (« idfa3 … rusum », mots absents du lexique) ; un retrait légitime « تم سحب » classé en "
      "risque élevé car « سحب » (tirage au sort) est dans le lexique des gains ; un reçu avec « رسوم التحويل » "
      "(frais de transfert) en risque moyen. Le retrait « تم سحب » a été corrigé ensuite (section « سحب »).\n")
    a("\n## Jeu de contrôle « سحب » : retrait ou tirage au sort ? (SYNTHÉTIQUE, arabe, jamais vu à l'entraînement)\n")
    a("11 messages écrits **avant** la correction du lexique des gains (`synthetic/draw_withdrawal_holdout.py`) : 6 "
      "messages légitimes sur des **retraits** (reçus, frais de retrait, plafond, discussion) et 5 arnaques au **tirage "
      "au sort**.\n")
    a("| Mode | Faux positifs (6 légitimes) | Arnaques détectées (5) |")
    a("|---|---|---|")
    for mode in MODES:
        dw = res["modes"][mode].get("draw_withdrawal_holdout")
        if dw:
            a(f"| {mode} | {_pct(dw['legit_false_positive_rate'])} | {_pct(dw['scam_detection_rate'])} |")
    a("\nAvant la correction (mode hybride) : 5 faux positifs sur 6, 5 arnaques sur 5.\n")
    a("\n## Lecture critique\n")
    a("- Les scores élevés viennent en grande partie du caractère **régulier** du corpus synthétique : mêmes marques "
      "fictives, mêmes domaines réservés (`.test`, `.example`, `.invalid`), mêmes structures de phrase. Sur de vrais SMS, "
      "il faut s'attendre à des chiffres **nettement plus bas**, surtout en somali et en arabizi.")
    a("- Le jeu adversarial est petit (30 messages) : un message = 3 à 5 points de pourcentage.")
    a("- **Correction des faux positifs somali (20/12)** : les notifications de paiement légitimes en somali sortaient en "
      "« risque moyen » (score 0,40-0,43) car le modèle associe « numéro + montant » aux arnaques, et le seul gabarit de ce "
      "type est dans le jeu de test. Correction **par règle explicable**, sans ajout de données calquées sur l'échec ni "
      "changement de seuil : un message qui a la forme d'une notification de transaction (montant + « waxaad heshay / "
      "haraaga cusub / vous avez reçu / الرصيد »…) et **aucun** signal d'arnaque (lien, demande de code, d'appel ou de "
      "renvoi, frais, urgence, menace, gain, contournement…) est plafonné à 0,30. Le gain est vérifié sur un jeu de "
      "contrôle écrit avant la correction (section ci-dessus). Risque : une fausse notification **sans aucune demande** "
      "reste en risque faible — elle ne demande rien, mais l'utilisateur doit toujours vérifier son solde dans l'application.")
    a("- **Tolérance aux fautes en somali (20/12)** : pour les seules entrées somali des lexiques, les lettres doublées "
      "sont réduites des deux côtés (« soo »/« so », « haraaga »/« haraga ») puis chaque mot d'au moins 5 lettres "
      "accepte **une** modification (lettre ajoutée, manquante, remplacée ou deux lettres inversées), jamais sur la "
      "première lettre. Les mots courts doivent correspondre exactement (« hadda » ≠ « haddii »). Risque : "
      "rapprochements de sens erronés (ex. « xirnaan » « sera fermé » rattaché à la menace « xiran ») ; à faire relire "
      "par un locuteur natif.")
    a("- **Urgence et notifications (20/12)** : un mot d'urgence seul n'empêche plus de reconnaître une notification "
      "de transaction (les opérateurs et les utilisateurs écrivent « Urgent: » ; « hadda » signifie aussi « solde "
      "actuel »). L'urgence reste un signal d'arnaque dès qu'il y a une demande. Le faux positif « Urgent: SahalPay… » "
      "du jeu de test était **connu** avant la correction : le gain est mesuré sur un jeu de contrôle écrit avant, pas "
      "sur ce message.")
    a("- **« Dépôt de » en français (20/12)** : reste compté comme frais à avancer, **sauf** s'il se lit comme un reçu "
      "(« effectué », « crédité », « enregistré », « reçu », « réussi », « confirmé » dans la même phrase, ou « j'ai "
      "fait le dépôt »), et jamais pour « dépôt de garantie ». Le cas d'origine venait du jeu de contrôle précédent : "
      "le gain est mesuré sur un nouveau jeu écrit avant la correction.")
    a("- **Frais pour débloquer de l'argent (20/12)** : nouveau trait `release_fee` = frais demandés + but « libérer / "
      "débloquer / activer / recevoir » (لتحرير، لفك، لاستلام، to unlock, si loo furo…) + une somme annoncée (formule de "
      "reçu, gain, ou au moins deux montants). Plancher de risque 0,72. Mesuré sur un jeu de contrôle écrit avant.")
    a("- **« سحب » en arabe (21/12)** : le mot seul (retrait **ou** tirage) ne compte plus comme gain ; seules les "
      "formes de tirage comptent (« في سحب », « في السحب », « السحب الشهري/الأسبوعي/السنوي », « السحب على », « سحب "
      "الجوائز », « سحب اليانصيب »). Mesuré sur un jeu de contrôle écrit avant.")
    a("- Transparence : deux corrections ont été faites après une première évaluation — un bug de distance d'édition "
      "(inversion de lettres « dcahs », trouvé par un test unitaire) et une variante orthographique somali (« ku "
      "guuleystay », vue en démonstration). Aucun seuil ni poids n'a été réglé sur le jeu de test.")
    a("- Prochaine étape indispensable : collecter, avec l'ANC et les opérateurs, un jeu de **vrais signalements "
      "anonymisés**, le faire annoter par des locuteurs natifs, et ré-évaluer.")
    a(f"\nLatence moyenne (hybride, CPU) : {h['latency_ms_per_message']} ms par message. "
      f"Durée totale de l'évaluation : {res['total_seconds']} s.\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def rewrite_report() -> None:
    """Regenerate docs/results.md from metrics.json without retraining."""
    res = json.loads((ROOT / "metrics.json").read_text(encoding="utf-8"))
    write_report(res, ROOT / "docs" / "results.md")


def main() -> dict:
    res = evaluate()
    (ROOT / "metrics.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    write_report(res, ROOT / "docs" / "results.md")
    h = res["modes"]["hybrid"]
    print(json.dumps({"hybrid_binary": h["binary"], "legit_fpr": h["legit_false_positive_rate"],
                      "adversarial": {k: h["adversarial"][k] for k in ("scam_detection_rate", "legit_false_positive_rate")},
                      "never_safe_violations": res["never_safe_rule"]["violations"],
                      "rules_only_f1": res["modes"]["rules_only"]["binary"]["f1"],
                      "ml_only_f1": res["modes"]["ml_only"]["binary"]["f1"]}, indent=2))
    return res


if __name__ == "__main__":
    main()
