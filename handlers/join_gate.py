"""
handlers/join_gate.py
Handles new chat members verification and timeouts.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Optional

from aiogram import types
from aiogram import F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from utils import now_ts, generate_numeric_captcha, generate_math_captcha
from config import cfg
from db import db
import strings

log = logging.getLogger(__name__)

# Map user_id -> asyncio.Task for timeout handling
_pending_verifications: dict[int, asyncio.Task] = {}
# Map user_id -> expected answer (for numeric captcha)
_pending_answers: dict[int, int] = {}


async def on_member_joined(event: types.ChatMemberUpdated, bot):
    """Call this when a user joins a group (aiogram's handler will pass member info)."""
    new_user = event.new_chat_member.user
    chat_id = event.chat.id
    await db.add_user(new_user.id, new_user.username, new_user.first_name, now_ts())

    if cfg.CAPTCHA_TYPE == "button":
        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(strings.VERIFY_PROMPT_BUTTON, callback_data=f"verify:{new_user.id}")]])
        await bot.send_message(chat_id, strings.WELCOME.format(first_name=new_user.first_name), reply_markup=kb)
        # start timeout
        task = asyncio.create_task(_start_timeout(chat_id, new_user.id, bot))
        _pending_verifications[new_user.id] = task
    else:
        # numeric captcha
        question, answer = generate_numeric_captcha(4)
        _pending_answers[new_user.id] = answer
        await bot.send_message(chat_id, strings.VERIFY_PROMPT_NUMERIC.format(captcha=question))
        task = asyncio.create_task(_start_timeout(chat_id, new_user.id, bot))
        _pending_verifications[new_user.id] = task


async def _start_timeout(chat_id: int, user_id: int, bot):
    """Kick user if they don't verify in time."""
    try:
        await asyncio.sleep(cfg.VERIFY_TIMEOUT_SECONDS)
        # if still pending, remove
        if user_id in _pending_verifications:
            await bot.ban_chat_member(chat_id, user_id)
            await bot.send_message(chat_id, strings.FAILED_VERIFY_MSG)
            _pending_verifications.pop(user_id, None)
            _pending_answers.pop(user_id, None)
            await db.set_banned(user_id, True)
    except asyncio.CancelledError:
        # verification completed
        return


async def handle_callback_query(callback: types.CallbackQuery):
    """Handle clicking the verify button."""
    data = callback.data or ""
    if not data.startswith("verify:"):
        return
    try:
        user_id = int(data.split(":", 1)[1])
    except Exception:
        return

    # only allow the intended user to verify
    if callback.from_user.id != user_id:
        await callback.answer("This button is not for you.", show_alert=True)
        return

    # mark verified
    await db.set_verified(user_id, True)
    task = _pending_verifications.pop(user_id, None)
    if task:
        task.cancel()
    _pending_answers.pop(user_id, None)
    await callback.message.edit_text(strings.VERIFIED_MSG)
    await callback.answer("Verified!")
