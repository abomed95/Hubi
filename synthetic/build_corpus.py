"""Build the SYNTHETIC Hubi corpus (reproducible, fixed seed).

    python -m synthetic.build_corpus            # writes data/synthetic/*.jsonl

Outputs (all marked SYNTHETIQUE):
* data/synthetic/hubi_corpus_SYNTHETIQUE.jsonl      labelled messages (>= 2000)
* data/synthetic/adversarial_SYNTHETIQUE.jsonl      hand-written evasion set (held out)
* data/synthetic/so_templates_needs_native_review_SYNTHETIQUE.csv
* data/synthetic/corpus_stats_SYNTHETIQUE.json
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter
from pathlib import Path

from synthetic.adversarial import ADVERSARIAL
from synthetic.templates import CODE_SWITCH, INSTITUTIONS, LEGIT, T

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "synthetic"
CORPUS_FILE = OUT_DIR / "hubi_corpus_SYNTHETIQUE.jsonl"
ADV_FILE = OUT_DIR / "adversarial_SYNTHETIQUE.jsonl"
SEED = 20261221

BRANDS = ["D-Cash", "SahalPay"]
OPERATORS = ["DjibTel", "TeleHorn"]
BANKS = ["HornBank"]
POSTS = ["PosteDJ"]
URL_WORDS = ["verif", "secure", "bonus", "update", "login", "promo", "aide", "confirm", "client", "service"]
TLDS = ["test", "example", "invalid"]
TIMES = {"fr": ["19h", "20h30", "9h", "17h"], "so": ["7", "8", "3", "5"], "ar": ["7", "8", "9", "5"],
         "en": ["7pm", "8:30", "9am", "5pm"]}


def fake_phone(rng: random.Random) -> str:
    # +253 99 is used as a fictitious prefix (not a mobile prefix in Djibouti; to be confirmed).
    d = [rng.randint(0, 9) for _ in range(6)]
    return f"+253 99 {d[0]}{d[1]} {d[2]}{d[3]} {d[4]}{d[5]}"


def fake_amount(rng: random.Random, lo: int, hi: int, lang: str) -> str:
    v = rng.randrange(lo, hi, 500)
    s = f"{v:,}".replace(",", " ")
    unit = {"fr": "FDJ", "so": "FDJ", "ar": "فرنك", "en": "DJF"}[lang]
    if lang == "ar" and rng.random() < 0.5:
        unit = "FDJ"
    return f"{s} {unit}"


def fake_url(rng: random.Random, brand_token: str) -> str:
    w = rng.choice(URL_WORDS)
    tld = rng.choice(TLDS)
    pattern = rng.randint(0, 4)
    if pattern == 0:
        host = f"{brand_token}-{w}.{tld}"
    elif pattern == 1:
        host = f"{w}-{brand_token}.{tld}"
    elif pattern == 2:
        host = f"{brand_token}.{w}-online.{tld}"
    elif pattern == 3:
        host = f"{w}{rng.randint(1, 99)}.{tld}"
    else:
        host = f"my-{brand_token}-{w}.{tld}"
    scheme = rng.choice(["http://", "https://", "", "www."])
    path = rng.choice(["", "/login", "/verif", f"/{rng.randint(1000, 9999)}"])
    return f"{scheme}{host}{path}"


def fake_short(rng: random.Random) -> str:
    host = rng.choice(["lnk.test", "cut.example", "go2.invalid"])
    tail = "".join(rng.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(5))
    return f"{rng.choice(['', 'https://'])}{host}/{tail}"


def fill(template: dict, rng: random.Random) -> str:
    lang = template["lang"]
    brand = rng.choice(BRANDS)
    bank = rng.choice(BANKS)
    token = rng.choice([brand.lower().replace("-", ""), rng.choice(OPERATORS).lower(), bank.lower(),
                        "dcahs", "sahal-pay", "djib-tel"])
    values = {
        "brand": brand,
        "op": rng.choice(OPERATORS),
        "bank": bank,
        "bank_l": bank.lower(),
        "post": rng.choice(POSTS),
        "amount": fake_amount(rng, 5000, 300000, lang),
        "amount2": fake_amount(rng, 1000, 90000, lang),
        "big": fake_amount(rng, 150000, 900000, lang),
        "small": fake_amount(rng, 1000, 15000, lang),
        "phone": fake_phone(rng),
        "url": fake_url(rng, token),
        "short": fake_short(rng),
        "code": str(rng.randint(1000, 999999)),
        "ref": f"TX{rng.randint(10000, 99999)}",
        "time": rng.choice(TIMES[lang]),
        "inst": rng.choice(INSTITUTIONS[lang]),
    }
    if rng.random() < 0.25 and "{phone}" in template["text"] and template["category"] != LEGIT:
        values["phone"] = f"+999 {rng.randint(10, 99)} {rng.randint(100, 999)} {rng.randint(1000, 9999)}"
    return template["text"].format(**values)


# ------------------------------------------------------------------ augmentations
def typo(text: str, rng: random.Random) -> str:
    words = text.split(" ")
    idx = [i for i, w in enumerate(words) if len(w) > 4 and w.isalpha()]
    for i in rng.sample(idx, k=min(len(idx), rng.randint(1, 2))):
        w = list(words[i])
        j = rng.randrange(1, len(w) - 1)
        if rng.random() < 0.5:
            w[j], w[j + 1] = w[j + 1], w[j]
        else:
            del w[j]
        words[i] = "".join(w)
    return " ".join(words)


OBFUSCATABLE = ["code", "PIN", "pin", "koodhka", "lien", "link", "gagné", "won", "colis", "bloqué",
                "urgent", "URGENT", "frais", "fee"]


def obfuscate(text: str, rng: random.Random) -> str:
    choice = rng.randint(0, 3)
    if choice == 0:
        for w in OBFUSCATABLE:
            if f" {w}" in text:
                sep = rng.choice([" ", ".", "-", "*"])
                return text.replace(f" {w}", " " + sep.join(w), 1)
    if choice == 1 and ("http" in text or ".test" in text or ".example" in text or ".invalid" in text):
        return text.replace("http", "hxxp").replace(".test", "[.]test").replace(".example", "[.]example")
    if choice == 2:
        pos = [i for i, c in enumerate(text) if c.isalpha()]
        out = list(text)
        for i in sorted(rng.sample(pos, k=min(3, len(pos))), reverse=True):
            out.insert(i, "\u200b")
        return "".join(out)
    leet = {"o": "0", "i": "1", "e": "3", "a": "4"}
    words = text.split(" ")
    idx = [i for i, w in enumerate(words) if len(w) > 5 and w.isalpha() and w.isascii()]
    if idx:
        i = rng.choice(idx)
        c = rng.choice([c for c in leet if c in words[i]] or ["o"])
        words[i] = words[i].replace(c, leet[c], 1)
    return " ".join(words)


def code_switch(text: str, lang: str, rng: random.Random) -> str:
    snippet = rng.choice(CODE_SWITCH[lang])
    return f"{snippet} {text}" if rng.random() < 0.6 else f"{text} {snippet}"


def build(seed: int = SEED, scam_per_template: int = 14, legit_per_template: int = 24) -> list[dict]:
    rng = random.Random(seed)
    rows, seen = [], set()
    for t in T:
        n = legit_per_template if t["category"] == LEGIT else scam_per_template
        made, attempts = 0, 0
        while made < n and attempts < n * 10:
            attempts += 1
            text = fill(t, rng)
            r = rng.random()
            variant = "base"
            if r < 0.12:
                text, variant = typo(text, rng), "typo"
            elif r < 0.22 and t["category"] != LEGIT:
                # evasion tricks are a scammer behaviour: not applied to legitimate messages
                text, variant = obfuscate(text, rng), "obfuscation"
            elif r < 0.32:
                text, variant = code_switch(text, t["lang"], rng), "code_switch"
            if text in seen:
                continue
            seen.add(text)
            made += 1
            rows.append({
                "id": f"{t['template_id']}#{made:02d}",
                "text": text,
                "label": t["category"],
                "is_scam": int(t["category"] != LEGIT),
                "lang": t["lang"],
                "script": t["script"],
                "template_id": t["template_id"],
                "variant": variant,
                "hard_negative": t["hard_negative"],
                "needs_native_review": t["lang"] == "so" or t["script"] == "latin" and t["lang"] == "ar",
                "synthetic": True,
            })
    return rows


def write_all(out_dir: Path = OUT_DIR, seed: int = SEED) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = build(seed)
    with open(out_dir / CORPUS_FILE.name, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(out_dir / ADV_FILE.name, "w", encoding="utf-8") as f:
        for i, a in enumerate(ADVERSARIAL):
            f.write(json.dumps({"id": f"adv_{i:02d}", **a, "synthetic": True}, ensure_ascii=False) + "\n")
    with open(out_dir / "so_templates_needs_native_review_SYNTHETIQUE.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["template_id", "category", "text_so", "status"])
        for t in T:
            if t["lang"] == "so":
                w.writerow([t["template_id"], t["category"], t["text"], "needs_native_review"])
    stats = {
        "WARNING": "SYNTHÉTIQUE - données fictives générées par gabarits, pas des messages réels",
        "seed": seed,
        "n_messages": len(rows),
        "n_templates": len(T),
        "by_label": Counter(r["label"] for r in rows),
        "by_lang": Counter(r["lang"] for r in rows),
        "by_variant": Counter(r["variant"] for r in rows),
        "n_adversarial": len(ADVERSARIAL),
        "needs_native_review": sum(r["needs_native_review"] for r in rows),
    }
    with open(out_dir / "corpus_stats_SYNTHETIQUE.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    return stats


def load_corpus(path: Path = CORPUS_FILE) -> list[dict]:
    if not path.exists():
        write_all(path.parent)
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_adversarial(path: Path = ADV_FILE) -> list[dict]:
    if not path.exists():
        write_all(path.parent)
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Génère le corpus SYNTHÉTIQUE de Hubi")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    args = ap.parse_args()
    print(json.dumps(write_all(args.out, args.seed), ensure_ascii=False, indent=2))
