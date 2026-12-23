"""LAN transport v0: sender seals a bundle and ships it over TCP to the drum."""
import socket
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import identity
import mesh

HOST = "127.0.0.1"
PORT = 4242
MESSAGE = "Oli otya? Obubaka buno butambudde ku waya."


def main():
    recipient = identity.load_identity()
    print("SEND: sealing to code", identity.get_code(recipient))

    sealed = mesh.seal_bundle(recipient, MESSAGE)
    print("SEND: sealed bundle,", len(sealed), "bytes - unreadable to anyone on the wire")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((HOST, PORT))
    sock.sendall(len(sealed).to_bytes(4, "big"))
    sock.sendall(sealed)
    print("SEND: bundle shipped over TCP")

    receipt = sock.recv(64)
    print("SEND: receipt from drum:", receipt.decode("utf-8"))
    sock.close()


if __name__ == "__main__":
    main()
