"""
Telegram admin/configuration bot.
This bot only stores and displays configuration. It does not connect to Free Fire,
create guest accounts, send game packets, or join guilds.
"""
import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID", "")  # Your numeric Telegram user ID

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
log = logging.getLogger(__name__)

CONFIG = {
    "region": "BD",
    "guild_id": "",
    "players": 4,
    "squad_size": 4,
}

def is_admin(update: Update) -> bool:
    user = update.effective_user
    return bool(user and ADMIN_ID and str(user.id) == ADMIN_ID)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("Access denied. Admin only.")
        return
    await update.message.reply_text(
        "Guild Bot Admin Configuration\\n"
        "/status - show settings\\n"
        "/setregion BD - set region\\n"
        "/setguild GUILD_ID - set guild ID\\n"
        "/setsquads 4|8|20 - set player count\\n"
        "Squad size is fixed at 4."
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("Access denied. Admin only.")
        return
    squads = CONFIG["players"] // CONFIG["squad_size"]
    await update.message.reply_text(
        f"Region: {CONFIG['region']}\\n"
        f"Guild ID: {CONFIG['guild_id'] or 'Not set'}\\n"
        f"Players: {CONFIG['players']}\\n"
        f"Squad size: 4\\n"
        f"Squads: {squads}\\n"
        "Mode: Configuration only (no in-game actions)"
    )

async def setregion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("Access denied. Admin only.")
        return
    if len(context.args) != 1:
        await update.message.reply_text("Usage: /setregion BD")
        return
    CONFIG["region"] = context.args[0].upper()
    await update.message.reply_text(f"Region set to {CONFIG['region']}.")

async def setguild(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("Access denied. Admin only.")
        return
    if len(context.args) != 1:
        await update.message.reply_text("Usage: /setguild GUILD_ID")
        return
    CONFIG["guild_id"] = context.args[0]
    await update.message.reply_text("Guild ID saved in bot memory.")

async def setsquads(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("Access denied. Admin only.")
        return
    if len(context.args) != 1 or not context.args[0].isdigit():
        await update.message.reply_text("Usage: /setsquads 4 (or 8 or 20)")
        return
    players = int(context.args[0])
    if players not in (4, 8, 20):
        await update.message.reply_text("Allowed values: 4, 8, 20.")
        return
    CONFIG["players"] = players
    await update.message.reply_text(
        f"Player count set to {players}; "
        f"{players // 4} squad(s) of 4."
    )

def main():
    if not BOT_TOKEN or BOT_TOKEN == "YOUR_BOT_TOKEN":
        raise RuntimeError("Set BOT_TOKEN in Render Environment Variables.")
    if not ADMIN_ID:
        raise RuntimeError("Set ADMIN_ID in Render Environment Variables.")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("setregion", setregion))
    app.add_handler(CommandHandler("setguild", setguild))
    app.add_handler(CommandHandler("setsquads", setsquads))
    app.run_polling()

if __name__ == "__main__":
    main()
