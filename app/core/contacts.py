"""Contacts: real SQLite store of paired keys, local names, blocklist."""
import os
import sqlite3

ZICA_DIR = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica")
DB_PATH = os.path.join(ZICA_DIR, "contacts.db")


def _connect():
    os.makedirs(ZICA_DIR, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init():
    conn = _connect()
    conn.execute("CREATE TABLE IF NOT EXISTS contacts (hash TEXT PRIMARY KEY, name TEXT, paired INTEGER, blocked INTEGER)")
    conn.commit()
    conn.close()


def add_contact(name, hash_code):
    init()
    conn = _connect()
    conn.execute("INSERT OR REPLACE INTO contacts (hash, name, paired, blocked) VALUES (?, ?, 1, 0)", (hash_code, name))
    conn.commit()
    conn.close()
    print("CONTACTS: paired with", name, "->", hash_code[:8])


def block(hash_code):
    init()
    conn = _connect()
    conn.execute("UPDATE contacts SET blocked = 1 WHERE hash = ?", (hash_code,))
    conn.commit()
    conn.close()
    print("CONTACTS: blocked", hash_code[:8])


def get_contacts():
    init()
    conn = _connect()
    rows = conn.execute("SELECT hash, name, paired FROM contacts WHERE blocked = 0").fetchall()
    conn.close()
    return rows


def is_known(hash_code):
    init()
    conn = _connect()
    row = conn.execute("SELECT name FROM contacts WHERE hash = ? AND blocked = 0", (hash_code,)).fetchone()
    conn.close()
    return row[0] if row else None


if __name__ == "__main__":
    add_contact("Mukasa", "e4a254c5a4ab6992cc1ebdd1f17afb43")
    add_contact("Aisha", "a1b2c3d4e5f60718293a4b5c6d7e8f90")
    print("CONTACTS: all =", get_contacts())
    print("CONTACTS: e4a254... is", is_known("e4a254c5a4ab6992cc1ebdd1f17afb43"))
    print("CONTACTS: a stranger is", is_known("ffffffffffffffffffffffffffffffff"))
    block("a1b2c3d4e5f60718293a4b5c6d7e8f90")
    print("CONTACTS: after blocking Aisha =", get_contacts())


def is_blocked(hash_code):
    init()
    c = _connect()
    r = c.execute("SELECT blocked FROM contacts WHERE hash=?", (hash_code,)).fetchone()
    c.close()
    return bool(r and r[0])

def unblock(hash_code):
    init()
    c = _connect()
    c.execute("UPDATE contacts SET blocked=0 WHERE hash=?", (hash_code,))
    c.commit(); c.close()
    print("CONTACTS: unblocked", hash_code[:8])
