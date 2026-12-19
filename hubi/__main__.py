"""Hubi command line.

    python -m hubi demo        # chat simulator (Streamlit, offline, no token)
    python -m hubi chat        # same in the terminal
    python -m hubi check "texte suspect"
    python -m hubi dashboard   # ANC radar dashboard (synthetic demo data)
    python -m hubi telegram    # Telegram bot (needs TELEGRAM_BOT_TOKEN)
    python -m hubi whatsapp    # WhatsApp webhook skeleton (FastAPI)
    python -m hubi train | corpus | eval | seed-radar | export-radar
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_dotenv() -> None:
    env = ROOT / ".env"
    if not env.exists():
        return
    for line in env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def _streamlit(app: str, port: int) -> int:
    try:
        import streamlit  # noqa: F401
    except ImportError:
        print("Streamlit n'est pas installé : lancement du chat en mode terminal.")
        return -1
    cmd = [sys.executable, "-m", "streamlit", "run", str(ROOT / "app" / app), "--server.headless", "true",
           "--server.port", str(port), "--browser.gatherUsageStats", "false"]
    print(f"Hubi : ouvrez http://localhost:{port} dans votre navigateur (Ctrl+C pour arrêter).")
    env = {**os.environ, "PYTHONPATH": str(ROOT) + os.pathsep + os.environ.get("PYTHONPATH", "")}
    return subprocess.call(cmd, cwd=ROOT, env=env)


def cmd_chat(record: bool) -> None:
    from hubi.core.pipeline import analyze_text

    print("Hubi 🛡️  - collez un message suspect (ligne vide ou Ctrl+D pour quitter).")
    while True:
        try:
            text = input("\n> ")
        except EOFError:
            break
        if not text.strip():
            break
        r = analyze_text(text, channel="cli", record=record)
        print("\n" + r.reply)


def main(argv: list[str] | None = None) -> int:
    _load_dotenv()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    sys.path.insert(0, str(ROOT))
    ap = argparse.ArgumentParser(prog="python -m hubi", description="Hubi - vérificateur d'arnaques")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("demo", help="simulateur de chat (Streamlit, hors ligne)")
    p.add_argument("--port", type=int, default=8501)
    sub.add_parser("chat", help="chat dans le terminal").add_argument("--record", action="store_true")
    p = sub.add_parser("check", help="analyser un texte")
    p.add_argument("text")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("dashboard", help="tableau de bord du radar")
    p.add_argument("--port", type=int, default=8502)
    sub.add_parser("telegram", help="bot Telegram")
    p = sub.add_parser("whatsapp", help="webhook WhatsApp (squelette)")
    p.add_argument("--port", type=int, default=8000)
    sub.add_parser("train", help="(ré)entraîner le modèle")
    sub.add_parser("corpus", help="regénérer le corpus SYNTHÉTIQUE")
    sub.add_parser("eval", help="évaluation -> metrics.json + docs/results.md")
    p = sub.add_parser("seed-radar", help="données de démonstration SYNTHÉTIQUES pour le radar")
    p.add_argument("--reset", action="store_true")
    p = sub.add_parser("export-radar", help="export CSV agrégé pour l'ANC")
    p.add_argument("--out", default="radar_export.csv")
    a = ap.parse_args(argv)

    if a.cmd == "demo":
        if _streamlit("chat_simulator.py", a.port) == -1:
            cmd_chat(record=True)
    elif a.cmd == "chat":
        cmd_chat(a.record)
    elif a.cmd == "check":
        from hubi.core.pipeline import analyze_text

        r = analyze_text(a.text, channel="cli")
        print(json.dumps(r.to_dict(), ensure_ascii=False, indent=2) if a.json else r.reply)
    elif a.cmd == "dashboard":
        if _streamlit("radar_dashboard.py", a.port) == -1:
            from hubi.radar import store
            from hubi.radar.demo_data import ensure_demo

            ensure_demo()
            print(store.export_csv())
    elif a.cmd == "telegram":
        from hubi.adapters.telegram_bot import run

        return run()
    elif a.cmd == "whatsapp":
        from hubi.adapters.whatsapp_webhook import serve

        serve(port=a.port)
    elif a.cmd == "train":
        from hubi.core.classifier import train_default

        train_default().save()
        print("Modèle entraîné et enregistré dans models/.")
    elif a.cmd == "corpus":
        from synthetic.build_corpus import write_all

        print(json.dumps(write_all(), ensure_ascii=False, indent=2))
    elif a.cmd == "eval":
        from eval.run_eval import main as run_eval

        run_eval()
    elif a.cmd == "seed-radar":
        from hubi.radar import store
        from hubi.radar.demo_data import seed_demo

        if a.reset:
            store.clear()
        print(f"{seed_demo()} événements SYNTHÉTIQUES ajoutés dans {store.db_path()}")
    elif a.cmd == "export-radar":
        from hubi.radar import store

        Path(a.out).write_text(store.export_csv(), encoding="utf-8")
        print(f"Export agrégé écrit dans {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
