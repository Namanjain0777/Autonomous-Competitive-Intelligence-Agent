from upstash_redis import Redis
import sqlite3
from config import UPSTASH_REDIS_URL, UPSTASH_REDIS_TOKEN, SQLITE_PATH

r = Redis(url=UPSTASH_REDIS_URL, token=UPSTASH_REDIS_TOKEN)

def init_db():
    con = sqlite3.connect(SQLITE_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS briefings (
            id         INTEGER PRIMARY KEY,
            created_at TEXT DEFAULT (datetime('now')),
            content    TEXT
        )
    """)
    con.commit()
    con.close()

def get_snapshot(url: str) -> str | None:
    val = r.get(f"snap:{url}")
    return val if val else None

def save_snapshot(url: str, content: str):
    r.set(f"snap:{url}", content, ex=60 * 60 * 48)

def save_briefing(content: str):
    con = sqlite3.connect(SQLITE_PATH)
    con.execute("INSERT INTO briefings (content) VALUES (?)", (content,))
    con.commit()
    con.close()

def get_recent_briefings(limit: int = 5) -> list:
    con = sqlite3.connect(SQLITE_PATH)
    rows = con.execute(
        "SELECT created_at, content FROM briefings ORDER BY id DESC LIMIT ?",
        (limit,)
    ).fetchall()
    con.close()
    return rows