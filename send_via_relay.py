"""Sender via relay: seals a bundle, sends to relay, relay forwards to drum."""
import socket
import os
import sys
import base64
import RNS

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import mesh

ZICA_DIR = os.path.expanduser("~/.zica")
SENDER_ID = os.path.join(ZICA_DIR, "sender_identity")
RECIPIENT_ID = os.path.join(ZICA_DIR, "recipient_identity")
RELAY_HOST = "127.0.0.1"
RELAY_PORT = 4243
MESSAGE = "Oli otya? Nze Nakato. Obubaka buno bwandikiddwa ku Makerere, bwatambudde ku relay."


def main():
    if not os.path.exists(SENDER_ID):
        sender = RNS.Identity()
        sender.to_file(SENDER_ID)
        print("SEND: created sender identity")
    else:
        sender = RNS.Identity.from_file(SENDER_ID)
        print("SEND: loaded sender identity")

    if not os.path.exists(RECIPIENT_ID):
        print("SEND: ERROR - recipient identity not found. Run setup first.")
        return
    recipient = RNS.Identity.from_file(RECIPIENT_ID)
    recipient_code = RNS.hexrep(recipient.hash, delimit=False)
    print("SEND: sealing to recipient", recipient_code[:8])

    sealed = mesh.seal_bundle(recipient, MESSAGE)
    sealed_b64 = base64.b64encode(sealed).decode("utf-8")
    print("SEND: sealed bundle,", len(sealed), "bytes")
    print("SEND: shipping to RELAY at", RELAY_HOST + ":" + str(RELAY_PORT))

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((RELAY_HOST, RELAY_PORT))
    sock.sendall(("STORE\n" + recipient_code + "\n" + sealed_b64 + "\n").encode("utf-8"))
    receipt = sock.recv(64).decode("utf-8").strip()
    print("SEND: relay replied:", receipt)
    sock.close()


if __name__ == "__main__":
    main()
