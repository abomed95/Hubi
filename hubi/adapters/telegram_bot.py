"""Hubi Telegram bot (python-telegram-bot v22, long polling).

    export TELEGRAM_BOT_TOKEN=...   # from @BotFather, never committed
    python -m hubi telegram

Commands: /start, /aide, /langue <so|ar|fr|en|auto>, /confidentialite.
Accepts text, links, photos (OCR optional) and voice notes (ASR optional).
The message content is never logged; only anonymised events go to the radar.
"""
from __future__ import annotations

import logging
import os

from ..core import explain
from ..core.pipeline import HubiResult, analyze_image, analyze_text, analyze_voice

log = logging.getLogger(__name__)

HELP = {
    "fr": "Transférez-moi le SMS ou le message suspect, un lien, une capture d'écran ou une note vocale.\n"
          "/langue so|ar|fr|en|auto : choisir la langue de réponse\n/confidentialite : ce que Hubi conserve",
    "so": "Ii soo gudbi SMS-ka ama fariinta shakiga leh, link, sawir shaashad ama fariin cod ah.\n"
          "/langue so|ar|fr|en|auto : dooro luqadda jawaabta\n/confidentialite : waxa Hubi kaydiyo",
    "ar": "أرسل لي الرسالة المشبوهة أو الرابط أو لقطة الشاشة أو الرسالة الصوتية.\n"
          "/langue so|ar|fr|en|auto : اختر لغة الرد\n/confidentialite : ما الذي يحتفظ به هوبي",
    "en": "Forward me the suspicious SMS or message, a link, a screenshot or a voice note.\n"
          "/langue so|ar|fr|en|auto : choose the reply language\n/confidentialite : what Hubi keeps",
}
PRIVACY = {
    "fr": "🔒 Hubi ne conserve jamais votre message. Pour le radar national, seuls sont enregistrés : le type d'arnaque, "
          "la langue, le canal, l'heure arrondie, le score et le domaine suspect.",
    "so": "🔒 Hubi weligii ma kaydiyo fariintaada. Raadaarka qaranka waxaa loogu kaydiyaa oo keliya: nooca khiyaanada, "
          "luqadda, kanaalka, saacadda la soo koobay, dhibcaha iyo domain-ka shakiga leh.",
    "ar": "🔒 هوبي لا يحتفظ أبدا برسالتك. للرادار الوطني يتم تسجيل: نوع الاحتيال واللغة والقناة والساعة التقريبية "
          "ودرجة الخطر والنطاق المشبوه فقط.",
    "en": "🔒 Hubi never keeps your message. For the national radar it only records the scam type, language, channel, "
          "rounded time, score and suspicious domain.",
}


def user_lang(user_data: dict, telegram_lang: str | None = None) -> str | None:
    """Explicit /langue choice, else the Telegram client language if supported, else None (auto)."""
    forced = user_data.get("lang")
    if forced in explain.LANGS:
        return forced
    if telegram_lang:
        code = telegram_lang.split("-")[0].lower()
        return code if code in explain.LANGS else None
    return None


def set_lang(user_data: dict, arg: str | None) -> str:
    arg = (arg or "").strip().lower()
    if arg in explain.LANGS:
        user_data["lang"] = arg
        return {"fr": "✅ Langue : français", "so": "✅ Luqadda: Soomaali", "ar": "✅ اللغة: العربية",
                "en": "✅ Language: English"}[arg]
    user_data.pop("lang", None)
    return "✅ auto (fr / so / ar / en)"


def reply_for_text(text: str, user_data: dict, telegram_lang: str | None = None) -> HubiResult:
    forced = user_data.get("lang") if user_data.get("lang") in explain.LANGS else None
    res = analyze_text(text, channel="telegram", lang_hint=forced or user_lang(user_data, telegram_lang),
                       record=True)
    if forced and res.ok and res.lang != forced:
        reasons = explain.choose_reasons(res.level, res.category, res.features, res.evidence,
                                         res.suspicious_domain, (res.p_scam_ml or 0) >= 0.5, forced)
        res.reply = explain.render(res.level, res.category, reasons, forced)
        res.lang = forced
    return res


def build_application(token: str):
    from telegram import Update
    from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

    def _tg_lang(update: Update) -> str | None:
        return update.effective_user.language_code if update.effective_user else None

    async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        lang = user_lang(context.user_data, _tg_lang(update))
        text = explain.system_message("welcome", lang) if lang else explain.multilingual("welcome")
        await update.message.reply_text(text + "\n\n" + HELP[lang or "fr"])

    async def aide(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_text(HELP[user_lang(context.user_data, _tg_lang(update)) or "fr"])

    async def langue(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_text(set_lang(context.user_data, context.args[0] if context.args else None))

    async def confidentialite(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_text(PRIVACY[user_lang(context.user_data, _tg_lang(update)) or "fr"])

    async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        res = reply_for_text(update.message.text or "", context.user_data, _tg_lang(update))
        context.user_data["last_lang"] = res.lang
        await update.message.reply_text(res.reply)

    async def on_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        photo = update.message.photo[-1]
        data = bytes(await (await photo.get_file()).download_as_bytearray())
        res = analyze_image(data, channel="telegram", caption=update.message.caption,
                            lang_hint=user_lang(context.user_data, _tg_lang(update)) or context.user_data.get("last_lang"),
                            record=True)
        await update.message.reply_text(res.reply)

    async def on_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        media = update.message.voice or update.message.audio
        data = bytes(await (await media.get_file()).download_as_bytearray())
        res = analyze_voice(data, channel="telegram",
                            lang_hint=user_lang(context.user_data, _tg_lang(update)) or context.user_data.get("last_lang"),
                            record=True)
        await update.message.reply_text(res.reply)

    async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
        log.error("erreur Telegram : %s", type(context.error).__name__)  # no message content in logs

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler(["aide", "help"], aide))
    app.add_handler(CommandHandler(["langue", "lang"], langue))
    app.add_handler(CommandHandler(["confidentialite", "privacy"], confidentialite))
    app.add_handler(MessageHandler(filters.PHOTO, on_photo))
    app.add_handler(MessageHandler(filters.VOICE | filters.AUDIO, on_voice))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    app.add_error_handler(on_error)
    return app


def run() -> int:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        print("TELEGRAM_BOT_TOKEN manquant. Créez un bot avec @BotFather, puis :\n"
              "  export TELEGRAM_BOT_TOKEN=xxxx   (ou copiez .env.example en .env)\n"
              "Pour une démo sans jeton : python -m hubi demo")
        return 2
    try:
        import telegram  # noqa: F401
    except ImportError:
        print("python-telegram-bot n'est pas installé : pip install -r requirements.txt")
        return 2
    from ..core.classifier import Engine

    logging.getLogger("httpx").setLevel(logging.WARNING)  # httpx logs URLs containing the token
    Engine.get()  # train/load before accepting messages
    print("Bot Hubi démarré (Ctrl+C pour arrêter).")
    build_application(token).run_polling()
    return 0
