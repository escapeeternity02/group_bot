# Telegram Join-Gate Bot (aiogram + Telethon)

A complete Telegram bot project implementing join-enforcement, Telethon invite resolution, admin panel, admin-reply flow, sqlite DB, and tests.

## Features
- Join gate: verify new members with an inline button or numeric captcha
- Telethon invite link resolver
- Admin commands: ban/unban, set welcome, view settings, /stats
- Report flow: user `/report` -> admins notified -> admin can reply to reporter
- SQLite persistence with auto-migration
- Polling and webhook-ready
- Dockerfile, docker-compose, Procfile
- Tests with pytest

## Quick start (polling, local)
1. Copy files into a project folder.
2. Create `.env` from `.env.example` and set your values.
3. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Create `data` directory:
   ```bash
   mkdir -p data
   ```
5. Run bot:
   ```bash
   python bot.py
   ```

## Run in webhook mode
1. Set `RUN_MODE=webhook` in `.env`.
2. Set `WEBHOOK_URL`, `WEBHOOK_HOST`, `WEBHOOK_PORT`.
3. Expose host with TLS (nginx or proxy). See detailed steps in README's webhook section.

## Docker
Build and run:
```bash
docker build -t tg-joingate-bot .
docker run --env-file .env -v $(pwd)/data:/app/data -it tg-joingate-bot
```

## Add admin
Set `ADMIN_IDS` in `.env` or use the `/addadmin` admin command (only initial admins can add).

## Troubleshooting
- `ModuleNotFoundError: aiogram` — ensure `pip install -r requirements.txt`
- SQLite `database is locked` — configure busy_timeout, close connections properly
- Telethon rate limits — Telethon provides backoff handlers; reduce request frequency

## Tests
Run:
```bash
pytest -q
```

## Checklist before first run
- [ ] Fill `.env` with `BOT_TOKEN`, `TELETHON_API_ID`, `TELETHON_API_HASH`
- [ ] Ensure `DATABASE_PATH` directory exists (create `data/`)
- [ ] Make sure `ADMIN_IDS` contains at least one Telegram numeric ID

## License
MIT
