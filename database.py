import sqlite3
from config import DATABASE_PATH

class Database:
    def __init__(self):
        self.conn = sqlite3.connect(DATABASE_PATH)
        self.conn.row_factory = sqlite3.Row
        self.setup()

    def setup(self):
        cur = self.conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS guild_settings (
            guild_id INTEGER PRIMARY KEY,
            enabled INTEGER NOT NULL DEFAULT 1,
            log_channel_id INTEGER
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS vanity_roles (
            guild_id INTEGER NOT NULL,
            vanity_text TEXT NOT NULL,
            role_id INTEGER NOT NULL,
            PRIMARY KEY (guild_id, vanity_text)
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS profile_settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
        """)

        self.conn.commit()

    def ensure_guild(self, guild_id: int):
        self.conn.execute(
            "INSERT OR IGNORE INTO guild_settings (guild_id, enabled) VALUES (?, 1)",
            (guild_id,)
        )
        self.conn.commit()

    def set_enabled(self, guild_id: int, enabled: bool):
        self.ensure_guild(guild_id)
        self.conn.execute(
            "UPDATE guild_settings SET enabled = ? WHERE guild_id = ?",
            (1 if enabled else 0, guild_id)
        )
        self.conn.commit()

    def is_enabled(self, guild_id: int) -> bool:
        self.ensure_guild(guild_id)
        row = self.conn.execute(
            "SELECT enabled FROM guild_settings WHERE guild_id = ?",
            (guild_id,)
        ).fetchone()
        return bool(row["enabled"]) if row else True

    def set_log_channel(self, guild_id: int, channel_id: int):
        self.ensure_guild(guild_id)
        self.conn.execute(
            "UPDATE guild_settings SET log_channel_id = ? WHERE guild_id = ?",
            (channel_id, guild_id)
        )
        self.conn.commit()

    def get_log_channel(self, guild_id: int):
        self.ensure_guild(guild_id)
        row = self.conn.execute(
            "SELECT log_channel_id FROM guild_settings WHERE guild_id = ?",
            (guild_id,)
        ).fetchone()
        return row["log_channel_id"] if row else None

    def set_vanity(self, guild_id: int, text: str, role_id: int):
        self.ensure_guild(guild_id)
        self.conn.execute(
            "INSERT OR REPLACE INTO vanity_roles (guild_id, vanity_text, role_id) VALUES (?, ?, ?)",
            (guild_id, text.strip().lower(), role_id)
        )
        self.conn.commit()

    def remove_vanity(self, guild_id: int, text: str) -> int:
        cur = self.conn.execute(
            "DELETE FROM vanity_roles WHERE guild_id = ? AND vanity_text = ?",
            (guild_id, text.strip().lower())
        )
        self.conn.commit()
        return cur.rowcount

    def list_vanity(self, guild_id: int):
        self.ensure_guild(guild_id)
        return self.conn.execute(
            "SELECT vanity_text, role_id FROM vanity_roles WHERE guild_id = ? ORDER BY vanity_text",
            (guild_id,)
        ).fetchall()

    def set_profile(self, key: str, value: str):
        self.conn.execute(
            "INSERT OR REPLACE INTO profile_settings (key, value) VALUES (?, ?)",
            (key, value)
        )
        self.conn.commit()
