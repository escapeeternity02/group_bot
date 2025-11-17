"""
telethon_worker.py
Provides helper to resolve invite links using Telethon.
"""

from __future__ import annotations

import asyncio
from typing import Optional, Tuple
import logging

from telethon import TelegramClient, errors
from telethon.tl.functions.messages import CheckChatInviteRequest

from config import cfg

log = logging.getLogger(__name__)

# Telethon client singleton
_telethon_client: Optional[TelegramClient] = None


async def get_telethon_client() -> TelegramClient:
    global _telethon_client
    if _telethon_client and _telethon_client.is_connected():
        return _telethon_client
    if not cfg.TELETHON_API_ID or not cfg.TELETHON_API_HASH:
        raise RuntimeError("Telethon API ID / HASH not configured")
    _telethon_client = TelegramClient("telethon_session", cfg.TELETHON_API_ID, cfg.TELETHON_API_HASH)
    await _telethon_client.start()
    return _telethon_client


async def resolve_invite(invite_link: str) -> Tuple[Optional[int], Optional[str]]:
    """
    Resolve an invite link. Returns tuple (chat_id, chat_title) or (None, None) on failure.
    Uses Telethon's CheckChatInviteRequest.
    """
    client = await get_telethon_client()
    try:
        # Telethon accepts invite hashes or full links
        result = await client(CheckChatInviteRequest(invite_link))
        # result could be ChatInvite or Chat object depending on the invite status
        # Extract id and title if present
        chat = getattr(result, "chat", None)
        if chat:
            return getattr(chat, "id", None), getattr(chat, "title", None)
        # Some responses might have a 'broadcast' or 'megagroup', handle generically
        if hasattr(result, "participants"):
            return None, None
    except errors.InviteHashInvalidError:
        log.warning("Invalid invite link: %s", invite_link)
    except Exception as exc:
        log.exception("Failed resolving invite: %s", exc)
    return None, None
