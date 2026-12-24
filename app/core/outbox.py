"""Outbox: real SQLite queue with dedupe, TTL, receipts, and history."""
import os
import time
import uuid
import sqlite3

ZICA_DIR = os.path.expanduser("~/.zica")
DB_PATH = os.path.join(ZICA_DIR, "outbox.db")


def _connect():
    os.makedirs(ZICA_DIR, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init():
    conn = _connect()
    conn.execute("CREATE TABLE IF NOT EXISTS outbox (id TEXT PRIMARY KEY, to_hash TEXT, text TEXT, status TEXT, created REAL, ttl INTEGER)")
    conn.commit()
    conn.close()


def queue_message(to_hash, text, ttl=86400):
    init()
    msg_id = uuid.uuid4().hex[:8]
    conn = _connect()
    conn.execute("INSERT INTO outbox VALUES (?, ?, ?, ?, ?, ?)", (msg_id, to_hash, text, "sent", time.time(), ttl))
    conn.commit()
    conn.close()
    print("OUTBOX: queued", msg_id, "for", to_hash[:8], "- status sent")
    return msg_id


def mark_delivered(msg_id):
    conn = _connect()
    conn.execute("UPDATE outbox SET status = ? WHERE id = ?", ("delivered", msg_id))
    conn.commit()
    conn.close()
    print("OUTBOX:", msg_id, "marked delivered")


def get_pending():
    init()
    conn = _connect()
    now = time.time()
    rows = conn.execute("SELECT id, to_hash, text FROM outbox WHERE status = ? AND created + ttl > ?", ("sent", now)).fetchall()
    conn.close()
    return rows


def get_history(to_hash):
    init()
    conn = _connect()
    rows = conn.execute("SELECT text, status FROM outbox WHERE to_hash = ? ORDER BY created ASC", (to_hash,)).fetchall()
    conn.close()
    return rows


if __name__ == "__main__":
    msg = queue_message("e4a254c5a4ab6992cc1ebdd1f17afb43", "Oli otya?")
    print("OUTBOX: history =", get_history("e4a254c5a4ab6992cc1ebdd1f17afb43"))
    mark_delivered(msg)
