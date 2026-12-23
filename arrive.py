"""Recipient arrives at the drum, picks up sealed bundles, decrypts them."""
import socket
import os
import sys
import base64
import RNS

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import mesh

ZICA_DIR = os.path.expanduser("~/.zica")
RECIPIENT_ID = os.path.join(ZICA_DIR, "recipient_identity")
HOST = "127.0.0.1"
PORT = 4242


def main():
    if not os.path.exists(RECIPIENT_ID):
        recipient = RNS.Identity()
        recipient.to_file(RECIPIENT_ID)
        print("ARRIVE: created recipient identity")
    else:
        recipient = RNS.Identity.from_file(RECIPIENT_ID)
        print("ARRIVE: loaded recipient identity")

    my_code = RNS.hexrep(recipient.hash, delimit=False)
    print("ARRIVE: my code =", my_code[:8])
    print("ARRIVE: arriving at drum at", HOST + ":" + str(PORT))

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((HOST, PORT))
    sock.sendall(("ARRIVE\n" + my_code + "\n").encode("utf-8"))

    data = sock.recv(16384).decode("utf-8")
    sock.close()
    lines = data.strip().split("\n")

    if lines[0] != "BUNDLES":
        print("ARRIVE: unexpected response:", lines[0])
        return

    count = int(lines[1])
    print("ARRIVE: drum handed over", count, "sealed bundle(s)")

    if count == 0:
        print("ARRIVE: nothing waiting for me")
        return

    for i, sealed_b64 in enumerate(lines[2:], 1):
        sealed = base64.b64decode(sealed_b64)
        opened = mesh.open_bundle(recipient, sealed)
        print("ARRIVE: bundle", i, "opened:", opened)


if __name__ == "__main__":
    main()
