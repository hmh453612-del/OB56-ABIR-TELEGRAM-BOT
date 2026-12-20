import asyncio
import json
import logging
import os
from pathlib import Path

from aiohttp import web
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("ob56-admin")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_IDS = {
    int(value.strip())
    for value in os.getenv("ADMIN_IDS", "").split(",")
    if value.strip().isdigit()
}
DATA_FILE = Path(os.getenv("DATA_FILE", "data/state.json"))
PORT = int(os.getenv("PORT", "10000"))
MAX_SQUADS = 30

def load_state():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            return {
                "squad_count": max(1, min(MAX_SQUADS, int(data.get("squad_count", 1)))),
                "enabled": bool(data.get("enabled", False)),
            }
        except (ValueError, OSError, TypeError):
            log.exception("Could not read state; using defaults")
    return {"squad_count": 1, "enabled": False}

state = load_state()

def save_state():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    temp = DATA_FILE.with_suffix(".tmp")
    temp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    temp.replace(DATA_FILE)

def is_admin(update: Update) -> bool:
    user = update.effective_user
    return bool(user and user.id in ADMIN_IDS)

def panel_text():
    status = "কনফিগারেশন চালু" if state["enabled"] else "বন্ধ"
    return (
        "🛠️ <b>OB56 Admin Control</b>\n\n"
        f"📦 নির্বাচিত স্কোয়াড: <b>{state['squad_count']}</b>\n"
        f"⚙️ কন্ট্রোল স্ট্যাটাস: <b>{status}</b>\n\n"
        "এখান থেকে স্কোয়াড সংখ্যা ও কন্ট্রোল কনফিগারেশন পরিবর্তন করুন।"
    )

def panel_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("➖ ১ কমান", callback_data="dec"),
         InlineKeyboardButton("➕ ১ বাড়ান", callback_data="inc")],
        [InlineKeyboardButton("১টি", callback_data="set:1"),
         InlineKeyboardButton("২টি", callback_data="set:2"),
         InlineKeyboardButton("৩টি", callback_data="set:3"),
         InlineKeyboardButton("৫টি", callback_data="set:5")],
        [InlineKeyboardButton("১০টি", callback_data="set:10"),
         InlineKeyboardButton("২০টি", callback_data="set:20"),
         InlineKeyboardButton("৩০টি", callback_data="set:30")],
        [InlineKeyboardButton(
            "▶️ কনফিগারেশন চালু" if not state["enabled"] else "⏹ কনফিগারেশন বন্ধ",
            callback_data="toggle"
        )],
        [InlineKeyboardButton("🔄 Refresh", callback_data="refresh")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.effective_message.reply_text("⛔ এই বটটি শুধু অনুমোদিত Admin-এর জন্য।")
        return
    await update.effective_message.reply_text(
        panel_text(), reply_markup=panel_keyboard(), parse_mode="HTML"
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.effective_message.reply_text("⛔ অনুমতি নেই।")
        return
    await update.effective_message.reply_text(
        panel_text(), reply_markup=panel_keyboard(), parse_mode="HTML"
    )

async def callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not query.from_user or query.from_user.id not in ADMIN_IDS:
        await query.edit_message_text("⛔ অনুমতি নেই।")
        return

    action = query.data or ""
    if action == "inc":
        state["squad_count"] = min(MAX_SQUADS, state["squad_count"] + 1)
    elif action == "dec":
        state["squad_count"] = max(1, state["squad_count"] - 1)
    elif action.startswith("set:"):
        try:
            state["squad_count"] = max(1, min(MAX_SQUADS, int(action.split(":", 1)[1])))
        except ValueError:
            pass
    elif action == "toggle":
        state["enabled"] = not state["enabled"]

    save_state()
    await query.edit_message_text(
        panel_text(), reply_markup=panel_keyboard(), parse_mode="HTML"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.effective_message.reply_text("⛔ অনুমতি নেই।")
        return
    await update.effective_message.reply_text(
        "/start — Admin panel\n/status — বর্তমান কনফিগারেশন\n/help — কমান্ড তালিকা\n\n"
        "নোট: এই সংস্করণে স্কোয়াড সংখ্যা ও কন্ট্রোল স্ট্যাটাস সংরক্ষণ হয়। "
        "এটি গেমে Guest Account তৈরি, ম্যাচ চালানো বা Guild Glory পরিবর্তন করে না।"
    )

async def health(request):
    return web.json_response({
        "ok": True,
        "service": "OB56 Telegram Admin",
        "telegram_bot": "running",
    })

async def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing")
    if not ADMIN_IDS:
        raise RuntimeError("ADMIN_IDS environment variable is missing")

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(callbacks))

    await app.initialize()
    await app.start()
    await app.updater.start_polling(drop_pending_updates=True)

    web_app = web.Application()
    web_app.router.add_get("/", health)
    web_app.router.add_get("/health", health)
    runner = web.AppRunner(web_app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()

    log.info("Telegram bot and HTTP health server started on port %s", PORT)
    try:
        await asyncio.Event().wait()
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()
        await runner.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
