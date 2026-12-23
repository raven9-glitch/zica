"""Network drum: same blind store/fetch, now reachable over TCP."""
import os, sys, RNS, time, sqlite3
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import identity

ZICA_DIR = os.path.expanduser("~/.zica")
DRUM_DB = os.path.join(ZICA_DIR, "drum_rns.db")

def init_db():
    os.makedirs(ZICA_DIR, exist_ok=True)
    c = sqlite3.connect(DRUM_DB)
    c.execute("CREATE TABLE IF NOT EXISTS bundles (id INTEGER PRIMARY KEY AUTOINCREMENT, recipient TEXT, sealed TEXT, created REAL)")
    c.commit(); c.close()

def store_bundle(rh, sb):
    c = sqlite3.connect(DRUM_DB)
    c.execute("INSERT INTO bundles (recipient, sealed, created) VALUES (?, ?, ?)", (rh, sb, time.time()))
    c.commit(); c.close()
    print("DRUM: stored sealed bundle for", rh[:8], "(cannot read it)")

def fetch_bundles(rh):
    c = sqlite3.connect(DRUM_DB)
    rows = c.execute("SELECT sealed FROM bundles WHERE recipient = ?", (rh,)).fetchall()
    c.execute("DELETE FROM bundles WHERE recipient = ?", (rh,))
    c.commit(); c.close()
    return [r[0] for r in rows]

def handle_inbound(data, packet):
    try:
        lines = data.decode("utf-8").strip().split("\n")
        cmd = lines[0]
        if cmd == "FETCH" and len(lines) >= 2:
            bs = fetch_bundles(lines[1])
            print("DRUM: fetch for", lines[1][:8], "handing over", len(bs))
            resp = "OK\n" + str(len(bs)) + "\n" + "".join(b + "\n---END---\n" for b in bs)
            RNS.Packet(packet.link, resp.encode("utf-8")).send()
        elif cmd == "STORE" and len(lines) >= 3:
            store_bundle(lines[1], lines[2])
            RNS.Packet(packet.link, b"STORED").send()
    except Exception as e:
        print("DRUM: parse error:", e)

def link_established(link):
    print("DRUM: secure link established from a device")
    link.set_packet_callback(handle_inbound)

def main():
    init_db()
    RNS.Reticulum()
    di = identity.load_identity()
    print("DRUM: my code =", identity.get_code(di))
    dd = RNS.Destination(di, RNS.Destination.IN, RNS.Destination.SINGLE, "zica", "drum")
    dd.set_link_established_callback(link_established)
    print("DRUM: listening over TCP on port 47531 (Ctrl+C to stop)")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("DRUM: shutting down")

if __name__ == "__main__":
    main()
