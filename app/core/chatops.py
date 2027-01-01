import os, json, sqlite3
ZICA = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica")
BL = os.path.join(ZICA, "blocklist.json")
OUTBOX = os.path.join(ZICA, "outbox.db")
def _load():
    if os.path.exists(BL):
        return json.load(open(BL))
    return []
def _save(b):
    os.makedirs(ZICA, exist_ok=True)
    json.dump(b, open(BL, "w"))
def block(h):
    b = _load()
    if h not in b:
        b.append(h)
    _save(b)
    print("CHATOPS: blocked", str(h)[:8])
def unblock(h):
    b = _load()
    if h in b:
        b.remove(h)
    _save(b)
def is_blocked(h):
    return h in _load()
def clear_chat(h):
    if not os.path.exists(OUTBOX):
        return
    conn = sqlite3.connect(OUTBOX)
    conn.execute("DELETE FROM outbox WHERE to_hash = ?", (h,))
    conn.commit()
    conn.close()
    print("CHATOPS: cleared chat", str(h)[:8])
