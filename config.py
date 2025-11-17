"""
config.py
Loads environment variables and exposes typed config values.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List

from dotenv import load_dotenv

load_dotenv()


def _comma_split(value: str | None) -> List[str]:
    if not value:
        return []
    return [p.strip() for p in value.split(",") if p.strip()]


@dataclass
class Config:
    BOT_TOKEN: str
    TELETHON_API_ID: int | None
    TELETHON_API_HASH: str | None
    DATABASE_PATH: str
    ADMIN_IDS: List[int]
    VERIFY_TIMEOUT_SECONDS: int
    CAPTCHA_TYPE: str
    RUN_MODE: str
    WEBHOOK_URL: str | None
    WEBHOOK_HOST: str
    WEBHOOK_PORT: int
    LOG_LEVEL: str

    @staticmethod
    def load() -> "Config":
        bot_token = os.getenv("BOT_TOKEN")
        if not bot_token:
            raise RuntimeError("BOT_TOKEN not set in environment")

        telethon_api_id = os.getenv("TELETHON_API_ID")
        telethon_api_id = int(telethon_api_id) if telethon_api_id else None
        telethon_api_hash = os.getenv("TELETHON_API_HASH") or None

        admin_ids_raw = _comma_split(os.getenv("ADMIN_IDS"))
        admin_ids = [int(x) for x in admin_ids_raw if x.isdigit()]

        return Config(
            BOT_TOKEN=bot_token,
            TELETHON_API_ID=telethon_api_id,
            TELETHON_API_HASH=telethon_api_hash,
            DATABASE_PATH=os.getenv("DATABASE_PATH", "./data/bot.db"),
            ADMIN_IDS=admin_ids,
            VERIFY_TIMEOUT_SECONDS=int(os.getenv("VERIFY_TIMEOUT_SECONDS", "120")),
            CAPTCHA_TYPE=os.getenv("CAPTCHA_TYPE", "button"),
            RUN_MODE=os.getenv("RUN_MODE", "polling"),
            WEBHOOK_URL=os.getenv("WEBHOOK_URL"),
            WEBHOOK_HOST=os.getenv("WEBHOOK_HOST", "0.0.0.0"),
            WEBHOOK_PORT=int(os.getenv("WEBHOOK_PORT", "8443")),
            LOG_LEVEL=os.getenv("LOG_LEVEL", "INFO"),
        )


cfg = Config.load()
