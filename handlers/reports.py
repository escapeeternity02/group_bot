"""
handlers/reports.py
Admin-side actions for handling reports.
"""

from __future__ import annotations

import logging
from aiogram import types

from db import db
import strings
from config import cfg

log = logging.getLogger(__name__)


async def cmd_list_reports(message: types.Message):
    if message.from_user.id not in cfg.ADMIN_IDS:
        await message.reply("Not authorized.")
        return
    reports = await db.get_pending_reports()
    if not reports:
        await message.reply("No pending reports.")
        return
    for r in reports:
        await message.reply(f"Report #{r['id']} from {r['reporter_id']}: {r['text']}", reply_markup=None)


async def cmd_reply_report(message: types.Message):
    """
    Admin replying to a report: format
    /replyreport <report_id> <text>
    """
    if message.from_user.id not in cfg.ADMIN_IDS:
        await message.reply("Not authorized.")
        return
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        await message.reply("Usage: /replyreport <report_id> <text>")
        return
    try:
        report_id = int(parts[1])
    except ValueError:
        await message.reply("Invalid report id.")
        return
    reply_text = parts[2]
    row = await db.fetchone("SELECT * FROM reports WHERE id = ?", (report_id,))
    if not row:
        await message.reply("Report not found.")
        return
    # send message to reporter
    try:
        await message.bot.send_message(row["reporter_id"], f"Admin reply: {reply_text}")
        await db.set_report_handled(report_id, message.from_user.id)
        await message.reply("Reply sent and report marked handled.")
    except Exception as exc:
        log.exception("Failed to send admin reply: %s", exc)
        await message.reply("Failed to send message to reporter.")
