import os, time, sqlite3
ZICA_DIR = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica")
DB = os.path.join(ZICA_DIR, "received.db")
def _c():
    os.makedirs(ZICA_DIR, exist_ok=True)
    return sqlite3.connect(DB)
def init():
    c = _c()
    c.execute("CREATE TABLE IF NOT EXISTS received (id INTEGER PRIMARY KEY AUTOINCREMENT, sender TEXT, text TEXT, ts REAL)")
    c.commit(); c.close()
def store(sender, text):
    init()
    c = _c()
    c.execute("INSERT INTO received (sender, text, ts) VALUES (?,?,?)", (sender, text, time.time()))
    c.commit(); c.close()
def get_for(sender):
    init()
    c = _c()
    rows = c.execute("SELECT sender, text, ts FROM received WHERE sender=? ORDER BY ts", (sender,)).fetchall()
    c.close()
    return rows
