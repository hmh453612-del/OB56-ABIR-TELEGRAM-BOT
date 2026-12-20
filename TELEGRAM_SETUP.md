# Telegram Admin Bot setup (Render)

This addition provides Telegram-only configuration commands. It does not invoke
the original `app.py` and does not perform Free Fire guest-account creation,
game-protocol requests, or automatic guild joining.

## Render
1. Push this repository to GitHub.
2. In Render, create a **Background Worker** from the repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `python bot.py`
5. Add Environment Variables:
   - `BOT_TOKEN`: your BotFather token (do not commit it to GitHub)
   - `ADMIN_ID`: your numeric Telegram user ID
6. Deploy.

## Telegram commands
- `/start`
- `/status`
- `/setregion BD`
- `/setguild YOUR_GUILD_ID`
- `/setsquads 4` (also accepts 8 or 20)

The settings are in memory and reset when the worker restarts. They are
configuration values only; no in-game action is performed.
