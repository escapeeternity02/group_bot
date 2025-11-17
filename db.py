"""
db.py
Simple sqlite wrapper using aiosqlite. Auto-creates tables on first run.
"""

from __future__ import annotations

import aiosqlite
import asyncio
from typing import Any, Optional

from config import cfg
import logging

log = logging.getLogger(__name__)
_db_lock = asyncio.Lock()


CREATE_TABLES_SQL = """
PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id INTEGER UNIQUE,
    username TEXT,
    first_name TEXT,
    joined_at INTEGER,
    verified INTEGER DEFAULT 0,
    banned INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS admins (
    telegram_id INTEGER PRIMARY KEY,
    added_by INTEGER,
    added_at INTEGER
);

CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reporter_id INTEGER,
    text TEXT,
    created_at INTEGER,
    handled_by INTEGER,
    status TEXT DEFAULT 'pending'
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);
"""


class Database:
    def __init__(self, path: str):
        self.path = path
        self._conn: Optional[aiosqlite.Connection] = None

    async def connect(self) -> None:
        self._conn = await aiosqlite.connect(self.path, timeout=30)
        # make rows as dict-like
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA foreign_keys = ON;")
        await self._conn.executescript(CREATE_TABLES_SQL)
        await self._conn.commit()
        log.info("Connected to DB at %s", self.path)

    async def close(self) -> None:
        if self._conn:
            await self._conn.close()
            self._conn = None

    async def execute(self, sql: str, params: tuple[Any, ...] = ()) -> None:
        if not self._conn:
            await self.connect()
        async with _db_lock:
            await self._conn.execute(sql, params)
            await self._conn.commit()

    async def fetchone(self, sql: str, params: tuple[Any, ...] = ()) -> Optional[aiosqlite.Row]:
        if not self._conn:
            await self.connect()
        async with _db_lock:
            cur = await self._conn.execute(sql, params)
            row = await cur.fetchone()
            await cur.close()
            return row

    async def fetchall(self, sql: str, params: tuple[Any, ...] = ()):
        if not self._conn:
            await self.connect()
        async with _db_lock:
            cur = await self._conn.execute(sql, params)
            rows = await cur.fetchall()
            await cur.close()
            return rows

    # Convenience methods for the bot
    async def add_user(self, telegram_id: int, username: str | None, first_name: str | None, joined_at: int):
        await self.execute(
            "INSERT OR IGNORE INTO users (telegram_id, username, first_name, joined_at) VALUES (?, ?, ?, ?)",
            (telegram_id, username, first_name, joined_at),
        )

    async def set_verified(self, telegram_id: int, verified: bool = True):
        await self.execute("UPDATE users SET verified = ? WHERE telegram_id = ?", (1 if verified else 0, telegram_id))

    async def set_banned(self, telegram_id: int, banned: bool = True):
        await self.execute("UPDATE users SET banned = ? WHERE telegram_id = ?", (1 if banned else 0, telegram_id))

    async def add_admin(self, telegram_id: int, added_by: int | None, added_at: int):
        await self.execute(
            "INSERT OR REPLACE INTO admins (telegram_id, added_by, added_at) VALUES (?, ?, ?)",
            (telegram_id, added_by, added_at),
        )

    async def get_admins(self):
        rows = await self.fetchall("SELECT * FROM admins")
        return rows

    async def add_report(self, reporter_id: int, text: str, created_at: int):
        await self.execute("INSERT INTO reports (reporter_id, text, created_at) VALUES (?, ?, ?)", (reporter_id, text, created_at))

    async def get_pending_reports(self):
        return await self.fetchall("SELECT * FROM reports WHERE status = 'pending'")

    async def set_report_handled(self, report_id: int, handled_by: int):
        await self.execute("UPDATE reports SET status = 'handled', handled_by = ? WHERE id = ?", (handled_by, report_id))


# singleton instance
db = Database(cfg.DATABASE_PATH)
