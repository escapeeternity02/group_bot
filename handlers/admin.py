"""
handlers/admin.py
Admin-only commands: /ban, /unban, /setwelcome, /stats, /addadmin
"""

from __future__ import annotations

import logging
from aiogram import types
from aiogram.filters import Command
from typing import List
import time

from config import cfg
from db import db
import strings

log = logging.getLogger(__name__)

def _is_admin(user_id: int) -> bool:
    return user_id in cfg.ADMIN_IDS


async def cmd_ban(message: types.Message):
    # /ban <user_id>
    if not _is_admin(message.from_user.id):
        await message.reply("You are not authorized to run this.")
        return
    parts = message.text.split()
    if len(parts) < 2:
        await message.reply("Usage: /ban <user_id>")
        return
    try:
        uid = int(parts[1])
    except ValueError:
        await message.reply("Invalid user id.")
        return
    # Record in DB and attempt to ban in groups where bot is present? We keep simple
    await db.set_banned(uid, True)
    await message.reply(f"User {uid} set as banned in DB.")


async def cmd_unban(message: types.Message):
    if not _is_admin(message.from_user.id):
        await message.reply("You are not authorized to run this.")
        return
    parts = message.text.split()
    if len(parts) < 2:
        await message.reply("Usage: /unban <user_id>")
        return
    try:
        uid = int(parts[1])
    except ValueError:
        await message.reply("Invalid user id.")
        return
    await db.set_banned(uid, False)
    await message.reply(f"User {uid} unbanned in DB.")


async def cmd_stats(message: types.Message):
    if not _is_admin(message.from_user.id):
        await message.reply("You are not authorized to run this.")
        return
    # fetch stats
    total_users = await db.fetchone("SELECT COUNT(*) AS c FROM users")
    verified = await db.fetchone("SELECT COUNT(*) AS c FROM users WHERE verified = 1")
    banned = await db.fetchone("SELECT COUNT(*) AS c FROM users WHERE banned = 1")
    await message.reply(
        f"Stats:\nTotal users: {total_users['c']}\nVerified: {verified['c']}\nBanned: {banned['c']}"
    )


async def cmd_setwelcome(message: types.Message):
    """/setwelcome <text> - store in settings table"""
    if not _is_admin(message.from_user.id):
        await message.reply("You are not authorized to run this.")
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.reply("Usage: /setwelcome <text>")
        return
    text = parts[1]
    await db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", ("welcome_text", text))
    await message.reply("Welcome text updated.")
