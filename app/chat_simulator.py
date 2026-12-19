"""Hubi chat simulator (Streamlit) - demo WITHOUT Telegram token and WITHOUT network.

    python -m hubi demo     (or: make demo)
"""
from __future__ import annotations

import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from hubi.core import explain  # noqa: E402
from hubi.core.classifier import Engine  # noqa: E402
from hubi.core.pipeline import analyze_image, analyze_text, analyze_voice  # noqa: E402

st.set_page_config(page_title="Hubi – simulateur", page_icon="🛡️", layout="centered")

EXAMPLES = {
    "🇫🇷 Vol de code PIN": "Service client D-Cash : pour sécuriser votre compte, envoyez-nous le code de confirmation que vous venez de recevoir.",
    "🇸🇴 Faux gain (somali)": "Hambalyo! Lambarkaaga ayaa ku guuleystay 150 000 FDJ. Si aad u hesho abaalmarinta, bixi 3 000 FDJ khidmad +253 99 41 22 10.",
    "🇩🇯 Usurpation (arabe)": "الجمارك: سيتم إيقاف شريحتك لعدم استكمال التسجيل. حدث بياناتك على http://djibtel-update.test خلال 24 ساعة.",
    "🇬🇧 Fake parcel": "PosteDJ: your parcel is held at customs. Pay a 2 500 DJF customs charge here postedj-track.invalid/pay within 48 hours.",
    "🕵️ Contournement": "Bonjour, donnez-moi le c o d e P.I.N reçu par SMS pour débloquer votre compte D-Cash",
    "🔤 Arabizi": "salam akhi, rbe7t jaiza 100 alf, ersel 2000 3ala +999 12 345 6789",
    "✅ Légitime : code OTP": "Votre code de vérification D-Cash est 482910. Ne le partagez avec personne, même un agent D-Cash.",
    "✅ Légitime : famille (so)": "Hooyo, caawa saacad 8 ayaan imanayaa, bariis ii dhig fadlan.",
}


@st.cache_resource(show_spinner="Chargement du modèle Hubi (premier lancement : entraînement local ~20 s)…")
def warm_engine():
    return Engine.get()


def bubble(text: str, lang: str) -> None:
    direction = "rtl" if lang == "ar" else "ltr"
    safe = html.escape(text).replace("\n", "<br>")
    st.markdown(f'<div dir="{direction}" style="text-align:{"right" if direction == "rtl" else "left"}">{safe}</div>',
                unsafe_allow_html=True)


warm_engine()
st.session_state.setdefault("history", [])

with st.sidebar:
    st.header("🛡️ Hubi")
    st.caption("Simulateur de conversation — fonctionne **hors ligne**, sans jeton Telegram.")
    lang_choice = st.selectbox("Langue de réponse", ["auto", "fr", "so", "ar", "en"], index=0,
                               help="« auto » : Hubi répond dans la langue du message.")
    record = st.toggle("Contribuer au radar national (anonymisé)", value=True,
                       help="Seuls la catégorie, la langue, le canal, l'heure arrondie, le domaine suspect et le score "
                            "sont enregistrés. Jamais le message.")
    show_details = st.toggle("Afficher les détails techniques", value=False)
    st.divider()
    st.subheader("Exemples (SYNTHÉTIQUES)")
    for label, text in EXAMPLES.items():
        if st.button(label, use_container_width=True):
            st.session_state["pending"] = text
    st.divider()
    up_img = st.file_uploader("Capture d'écran", type=["png", "jpg", "jpeg", "webp"])
    up_audio = st.file_uploader("Note vocale", type=["ogg", "oga", "mp3", "wav", "m4a"])
    if st.button("Effacer la conversation"):
        st.session_state["history"] = []
    st.caption("Exemples fictifs : domaines réservés (.test/.example/.invalid), numéros fictifs.")

st.title("Hubi 🛡️")
st.write("Envoyez un SMS, un lien, une capture ou une note vocale suspects. "
         "Hubi répond en **somali, arabe, français ou anglais**.")

hint = None if lang_choice == "auto" else lang_choice


def handle(result, user_display: str) -> None:
    lang = result.lang if lang_choice == "auto" else lang_choice
    reply = result.reply
    if lang_choice != "auto" and result.ok and result.level:
        # re-render in the forced language
        reply = explain.render(result.level, result.category, explain.choose_reasons(
            result.level, result.category, result.features, result.evidence, result.suspicious_domain,
            ml_used=(result.p_scam_ml or 0) >= 0.5, lang=lang_choice), lang_choice, transcript=result.transcript)
    st.session_state["history"].append({"role": "user", "text": user_display, "lang": result.lang})
    st.session_state["history"].append({"role": "assistant", "text": reply, "lang": lang,
                                        "details": result.to_dict()})


if up_img is not None and st.session_state.get("last_img") != up_img.file_id:
    st.session_state["last_img"] = up_img.file_id
    handle(analyze_image(up_img.getvalue(), channel="simulator", lang_hint=hint, record=record),
           f"🖼️ {up_img.name}")
if up_audio is not None and st.session_state.get("last_audio") != up_audio.file_id:
    st.session_state["last_audio"] = up_audio.file_id
    handle(analyze_voice(up_audio.getvalue(), channel="simulator", lang_hint=hint,
                         suffix=Path(up_audio.name).suffix or ".ogg", record=record), f"🎤 {up_audio.name}")

typed = st.chat_input("Collez ici le message suspect…")
pending = st.session_state.pop("pending", None) or typed
if pending:
    handle(analyze_text(pending, channel="simulator", lang_hint=hint, record=record), pending)

if not st.session_state["history"]:
    with st.chat_message("assistant", avatar="🛡️"):
        for l in ("fr", "so", "ar"):
            bubble(explain.system_message("welcome", l), l)

for msg in st.session_state["history"]:
    with st.chat_message(msg["role"], avatar="🛡️" if msg["role"] == "assistant" else "👤"):
        bubble(msg["text"], msg["lang"])
        if show_details and msg.get("details"):
            d = msg["details"]
            st.caption(f"risque={d['risk']} · règles={d['rule_score']} · ML P(arnaque)={d['p_scam_ml']} · "
                       f"mode={d['mode']} · langue={d['lang']} · catégorie={d['category']}")
            st.caption("signaux : " + (", ".join(d["features"]) or "aucun"))
