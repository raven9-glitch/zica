import os, sys, json, time, sqlite3, threading
import RNS
DIR = os.path.join(os.path.expanduser("~"), ".zica_drum")
CFG = os.path.join(DIR, "config")
IDF = os.path.join(DIR, "identity")
DB = os.path.join(DIR, "drum.db")
CONF = "[reticulum]" + chr(10) + "  enable_transport = Yes" + chr(10) + "  share_instance = No" + chr(10) + chr(10) + "[logging]" + chr(10) + "  loglevel = 4" + chr(10) + chr(10) + "[interfaces]" + chr(10) + "  [[Drum TCP]]" + chr(10) + "    type = TCPServerInterface" + chr(10) + "    enabled = Yes" + chr(10) + "    listen_ip = 0.0.0.0" + chr(10) + "    listen_port = 4242" + chr(10) + "  [[Auto]]" + chr(10) + "    type = AutoInterface" + chr(10) + "    enabled = Yes" + chr(10)
def ensure():
    os.makedirs(DIR, exist_ok=True)
    if not os.path.exists(CFG): open(CFG, "w").write(CONF)
def db():
    ensure()
    return sqlite3.connect(DB)
def init():
    c = db()
    c.execute("CREATE TABLE IF NOT EXISTS bundles (id INTEGER PRIMARY KEY AUTOINCREMENT, dest TEXT, payload TEXT, ts REAL)")
    c.commit(); c.close()
def store(dest, payload):
    init(); c = db()
    c.execute("INSERT INTO bundles (dest, payload, ts) VALUES (?,?,?)", (dest, payload, time.time()))
    c.commit(); c.close()
    print("DRUM: holding for", dest[:8])
def held(dest):
    init(); c = db()
    r = c.execute("SELECT id, payload FROM bundles WHERE dest=? ORDER BY ts", (dest,)).fetchall()
    c.close(); return r
def drop(ids):
    if not ids: return
    c = db()
    for i in ids: c.execute("DELETE FROM bundles WHERE id=?", (i,))
    c.commit(); c.close()
class Drum:
    aspect_filter = "zica"
    def __init__(self):
        ensure(); init()
        RNS.Reticulum(configdir=DIR)
        if os.path.exists(IDF): self.ident = RNS.Identity.from_file(IDF)
        else:
            self.ident = RNS.Identity()
            self.ident.to_file(IDF)
        self.dest = RNS.Destination(self.ident, RNS.Destination.IN, RNS.Destination.SINGLE, "zica", "drum")
        self.dest.set_link_established_callback(self.linked)
        RNS.Transport.register_announce_handler(self)
        self.code = RNS.hexrep(self.ident.hash, delimit=False)
        print("")
        print("DRUM READY")
        print("Drum code (pair this on phones):", self.code)
        print("Listening on port 4242")
        print("")
    def linked(self, link):
        link.set_packet_callback(self.packet)
        print("DRUM: phone connected")
    def packet(self, data, packet):
        try:
            msg = json.loads(data.decode("utf-8"))
        except Exception:
            store("broadcast", data.decode("utf-8", "replace"))
            return
        t = msg.get("type")
        if t == "store":
            store(str(msg.get("to", "")), json.dumps(msg))
        elif t == "fetch":
            who = str(msg.get("for", ""))
            rows = held(who)
            ids = []
            for i, payload in rows:
                try:
                    packet.link.send(payload.encode("utf-8"))
                    ids.append(i)
                except Exception as e: print("DRUM: forward fail", e)
            drop(ids)
            print("DRUM: forwarded", len(ids), "to", who[:8])
    def received_announce(self, dh, ident, app_data):
        pass
    def run(self):
        while True:
            try: self.dest.announce()
            except Exception as e: print("DRUM: announce fail", e)
            time.sleep(15)
if __name__ == "__main__":
    Drum().run()
