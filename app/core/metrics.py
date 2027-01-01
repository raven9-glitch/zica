import os, sqlite3
ZICA = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica")
OUTBOX = os.path.join(ZICA, "outbox.db")
def stats():
    try:
        import contacts
        c = len(contacts.get_contacts())
    except Exception:
        c = 0
    m = 0
    if os.path.exists(OUTBOX):
        conn = sqlite3.connect(OUTBOX)
        m = conn.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
        conn.close()
    sz = os.path.getsize(OUTBOX) if os.path.exists(OUTBOX) else 0
    return {"contacts": c, "messages": m, "storage": sz}
def summary():
    st = stats()
    mb = round(st["storage"] / 1048576.0, 2)
    return "Contacts " + str(st["contacts"]) + " - Messages " + str(st["messages"]) + " - Storage " + str(mb) + " MB"
