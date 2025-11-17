import asyncio
import os
import tempfile
import pytest
from db import Database

@pytest.mark.asyncio
async def test_db_create_and_insert(tmp_path):
    db_path = tmp_path / "test.db"
    database = Database(str(db_path))
    await database.connect()
    await database.add_user(1111, "bob", "Bob", 0)
    row = await database.fetchone("SELECT * FROM users WHERE telegram_id = ?", (1111,))
    assert row["username"] == "bob"
    await database.close()
