"""LAN transport v0: drum listens on TCP, receives sealed bundles, opens them."""
import socket
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import identity
import mesh

HOST = "127.0.0.1"
PORT = 4242


def main():
    drum = identity.load_identity()
    print("DRUM: my code =", identity.get_code(drum))
    print("DRUM: listening on", HOST, "port", PORT)

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(1)
    print("DRUM: waiting for a sender...")

    conn, addr = server.accept()
    print("DRUM: sender connected from", addr)

    raw_len = conn.recv(4)
    if not raw_len:
        print("DRUM: no data, closing")
        conn.close()
        server.close()
        return
    length = int.from_bytes(raw_len, "big")
    data = b""
    while len(data) < length:
        chunk = conn.recv(length - len(data))
        if not chunk:
            break
        data += chunk

    print("DRUM: received sealed bundle,", len(data), "bytes")
    opened = mesh.open_bundle(drum, data)
    print("DRUM: OPENED:", opened)

    conn.sendall(b"DELIVERED")
    conn.close()
    server.close()
    print("DRUM: done")


if __name__ == "__main__":
    main()
