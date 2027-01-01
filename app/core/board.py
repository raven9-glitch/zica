import os, time, sqlite3
ZICA_DIR = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica")
DB = os.path.join(ZICA_DIR, "board.db")
def _c():
    os.makedirs(ZICA_DIR, exist_ok=True)
    return sqlite3.connect(DB)
def init():
    c = _c()
    c.execute("CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY AUTOINCREMENT, author TEXT, text TEXT, ts REAL)")
    c.commit(); c.close()
def post(author, text):
    init(); c = _c()
    c.execute("INSERT INTO posts (author, text, ts) VALUES (?,?,?)", (author, text, time.time()))
    c.commit(); c.close()
def recent(limit=50):
    init(); c = _c()
    r = c.execute("SELECT author, text, ts FROM posts ORDER BY ts DESC LIMIT ?", (limit,)).fetchall()
    c.close(); return r
def purge(hours=24):
    init(); c = _c()
    c.execute("DELETE FROM posts WHERE ts < ?", (time.time() - hours * 3600,))
    c.commit(); c.close()
