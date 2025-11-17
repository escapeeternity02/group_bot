"""
handlers/users.py
User-facing commands: /start, /report, and message handlers for captcha replies.
"""

from __future__ import annotations

import logging
from aiogram import types
from aiogram.filters import Command
from typing import Optional

from db import db
from utils import now_ts
import strings
from handlers.join_gate import _pending_answers, _pending_verifications

log = logging.getLogger(__name__)


async def cmd_start(message: types.Message):
    await message.reply("Hello! I'm the group join gate bot. I verify new users.")


async def cmd_report(message: types.Message):
    """Usage: /report <text>"""
    if not message.text or len(message.text.split(maxsplit=1)) < 2:
        await message.reply("Usage: /report <message>")
        return
    text = message.text.split(maxsplit=1)[1]
    await db.add_report(message.from_user.id, text, now_ts())
    await message.reply("Thank you. Admins will review your report.")
    # Notify admins - simplest approach: fetch admins and send messages
    admins = await db.get_admins()
    for a in admins:
        try:
            await message.bot.send_message(a["telegram_id"], strings.ADMIN_NEW_REPORT.format(username=message.from_user.username or "unknown", telegram_id=message.from_user.id, text=text))
        except Exception as exc:
            log.exception("Failed to notify admin %s: %s", a["telegram_id"], exc)


async def handle_text(message: types.Message):
    """
    Handles numeric captcha replies when CAPTCHa type is numeric.
    """
    if message.from_user.id not in _pending_answers:
        return
    try:
        answer = int(message.text.strip())
    except ValueError:
        await message.reply("Please reply with the numeric captcha only.")
        return
    expected = _pending_answers.get(message.from_user.id)
    if expected is None:
        return
    if answer == expected:
        await db.set_verified(message.from_user.id, True)
        # cancel timeout
        task = _pending_verifications.pop(message.from_user.id, None)
        if task:
            task.cancel()
        _pending_answers.pop(message.from_user.id, None)
        await message.reply(strings.VERIFIED_MSG)
    else:
        await message.reply("Incorrect captcha. Try again.")
