"""Real Reticulum Drum: Announces, accepts links, stores/fetches sealed bundles."""
import os
import sys
import RNS
import time
import sqlite3
import base64

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import identity

ZICA_DIR = os.path.expanduser("~/.zica")
DRUM_DB = os.path.join(ZICA_DIR, "drum_rns.db")


def init_db():
    os.makedirs(ZICA_DIR, exist_ok=True)
    conn = sqlite3.connect(DRUM_DB)
    conn.execute("CREATE TABLE IF NOT EXISTS bundles (id INTEGER PRIMARY KEY AUTOINCREMENT, recipient TEXT, sealed TEXT, created REAL)")
    conn.commit()
    conn.close()


def store_bundle(recipient_hash, sealed_b64):
    conn = sqlite3.connect(DRUM_DB)
    conn.execute("INSERT INTO bundles (recipient, sealed, created) VALUES (?, ?, ?)", (recipient_hash, sealed_b64, time.time()))
    conn.commit()
    conn.close()
    print("DRUM: stored sealed bundle for", recipient_hash[:8], "(cannot read it)")


def fetch_bundles(recipient_hash):
    conn = sqlite3.connect(DRUM_DB)
    rows = conn.execute("SELECT sealed FROM bundles WHERE recipient = ?", (recipient_hash,)).fetchall()
    conn.execute("DELETE FROM bundles WHERE recipient = ?", (recipient_hash,))
    conn.commit()
    conn.close()
    return [r[0] for r in rows]


def handle_inbound(data, packet):
    try:
        text = data.decode("utf-8")
        lines = text.strip().split("\n")
        cmd = lines[0]
        
        if cmd == "FETCH" and len(lines) >= 2:
            req_hash = lines[1]
            print("DRUM: fetch request for", req_hash[:8])
            bundles = fetch_bundles(req_hash)
            print("DRUM: handing over", len(bundles), "bundle(s)")
            response = "OK\n" + str(len(bundles)) + "\n"
            for b in bundles:
                response += b + "\n---END---\n"
            RNS.Packet(packet.link, response.encode("utf-8")).send()
            
        elif cmd == "STORE" and len(lines) >= 3:
            recipient_hash = lines[1]
            sealed_b64 = lines[2]
            store_bundle(recipient_hash, sealed_b64)
            RNS.Packet(packet.link, b"STORED").send()
    except Exception as e:
        print("DRUM: error parsing inbound:", e)


def link_established(link):
    print("DRUM: secure link established")
    link.set_packet_callback(handle_inbound)


def main():
    init_db()
    print("Initializing Reticulum...")
    reticulum = RNS.Reticulum()
    print("Reticulum ready.")

    drum_identity = identity.load_identity()
    print("DRUM: my code =", identity.get_code(drum_identity))

    drum_dest = RNS.Destination(drum_identity, RNS.Destination.IN, RNS.Destination.SINGLE, "zica", "drum")
    print("DRUM: listening on destination:", RNS.hexrep(drum_dest.hash, delimit=False))

    drum_dest.set_link_established_callback(link_established)

    print("DRUM: waiting for senders... (Press Ctrl+C to stop)")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nDRUM: shutting down")
        reticulum.exit_handler()


if __name__ == "__main__":
    main()
