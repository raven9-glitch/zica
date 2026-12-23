"""Drum: stores sealed bundles, hands them over when recipient arrives."""
"""The drum CANNOT read the bundles. It only knows who they are for."""
import socket
import os
import sys
import sqlite3
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import identity

ZICA_DIR = os.path.expanduser("~/.zica")
DRUM_DB = os.path.join(ZICA_DIR, "drum.db")
HOST = "127.0.0.1"
PORT = 4242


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


def fetch_and_clear(recipient_hash):
    conn = sqlite3.connect(DRUM_DB)
    rows = conn.execute("SELECT sealed FROM bundles WHERE recipient = ?", (recipient_hash,)).fetchall()
    conn.execute("DELETE FROM bundles WHERE recipient = ?", (recipient_hash,))
    conn.commit()
    conn.close()
    return [r[0] for r in rows]


def handle(conn):
    import base64
    data = conn.recv(8192).decode("utf-8")
    lines = data.strip().split("\n")
    cmd = lines[0]

    if cmd == "STORE" and len(lines) >= 3:
        recipient = lines[1]
        sealed = lines[2]
        store_bundle(recipient, sealed)
        print("DRUM: stored sealed bundle for", recipient[:8], "(cannot read it)")
        conn.sendall(b"STORED\n")

    elif cmd == "ARRIVE" and len(lines) >= 2:
        recipient = lines[1]
        bundles = fetch_and_clear(recipient)
        print("DRUM:", recipient[:8], "arrived - handing over", len(bundles), "bundle(s)")
        response = "BUNDLES\n" + str(len(bundles)) + "\n"
        for sealed in bundles:
            response += sealed + "\n"
        conn.sendall(response.encode("utf-8"))

    conn.close()


def main():
    init_db()
    drum = identity.load_identity()
    print("DRUM: my code =", identity.get_code(drum))
    print("DRUM: listening on", HOST, "port", PORT)

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)

    while True:
        conn, addr = server.accept()
        handle(conn)


if __name__ == "__main__":
    main()
