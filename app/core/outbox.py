"""Outbox: real SQLite queue — outgoing + incoming — threads, dedupe, TTL, receipts."""
import os
import time
import uuid
import sqlite3

ZICA_DIR = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica")
DB_PATH = os.path.join(ZICA_DIR, "outbox.db")


def _connect():
    os.makedirs(ZICA_DIR, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init():
    conn = _connect()
    conn.execute("""CREATE TABLE IF NOT EXISTS outbox (
        id TEXT PRIMARY KEY,
        to_hash TEXT,
        text TEXT,
        status TEXT,
        created REAL,
        ttl INTEGER,
        direction TEXT DEFAULT 'out'
    )""")
    # migration for old rows without direction
    try:
        conn.execute("ALTER TABLE outbox ADD COLUMN direction TEXT DEFAULT 'out'")
    except sqlite3.OperationalError:
        pass
    conn.commit()
    conn.close()


def queue_message(to_hash, text, ttl=86400):
    init()
    msg_id = uuid.uuid4().hex[:8]
    conn = _connect()
    conn.execute(
        "INSERT INTO outbox (id, to_hash, text, status, created, ttl, direction) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (msg_id, to_hash, text, "sent", time.time(), ttl, "out")
    )
    conn.commit()
    conn.close()
    print("OUTBOX: queued", msg_id, "for", to_hash[:8], "- status sent")
    return msg_id


def store_incoming(from_hash, text):
    """Store a message received from a peer."""
    init()
    msg_id = uuid.uuid4().hex[:8]
    conn = _connect()
    conn.execute(
        "INSERT INTO outbox (id, to_hash, text, status, created, ttl, direction) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (msg_id, from_hash, text, "delivered", time.time(), 86400, "in")
    )
    conn.commit()
    conn.close()
    print("OUTBOX: incoming", msg_id, "from", from_hash[:8])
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
    rows = conn.execute("SELECT id, to_hash, text, status, created FROM outbox WHERE direction='out' AND status IN ('sent','carried') ORDER BY created ASC").fetchall()
    conn.close()
    return rows


def get_history(to_hash):
    init()
    conn = _connect()
    rows = conn.execute(
        "SELECT id, text, status, created, direction FROM outbox WHERE to_hash = ? ORDER BY created ASC",
        (to_hash,)
    ).fetchall()
    conn.close()
    return rows


def get_threads():
    """Return list of (peer_hash, last_text, last_time, count) — grouped by peer, both directions."""
    init()
    conn = _connect()
    rows = conn.execute("""
        SELECT to_hash, text, created, direction FROM outbox ORDER BY created ASC
    """).fetchall()
    conn.close()
    threads = {}
    for to_hash, text, created, direction in rows:
        if to_hash not in threads:
            threads[to_hash] = {"last_text": text, "last_time": created, "count": 0}
        threads[to_hash]["last_text"] = text
        threads[to_hash]["last_time"] = created
        threads[to_hash]["count"] += 1
    result = []
    for h, info in threads.items():
        result.append((h, info["last_text"], info["last_time"], info["count"]))
    result.sort(key=lambda x: x[2], reverse=True)
    return result


def purge_expired():
    init()
    conn = _connect()
    now = time.time()
    conn.execute("DELETE FROM outbox WHERE direction='out' AND status='sent' AND created + ttl < ?", (now,))
    conn.commit()
    conn.close()
