"""Relay: receives sealed bundles, forwards them to the next hop."""
"""The relay CANNOT read the bundles. It only knows where to send them."""
import socket
import os

RELAY_HOST = "127.0.0.1"
RELAY_PORT = 4243
DRUM_HOST = "127.0.0.1"
DRUM_PORT = 4242


def main():
    print("RELAY: listening on", RELAY_HOST, "port", RELAY_PORT)
    print("RELAY: forwarding to drum at", DRUM_HOST, "port", DRUM_PORT)

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((RELAY_HOST, RELAY_PORT))
    server.listen(5)

    while True:
        conn, addr = server.accept()
        data = conn.recv(8192)
        print("RELAY: received", len(data), "bytes from", addr)
        print("RELAY: forwarding to drum (cannot read it)")

        drum_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        drum_sock.connect((DRUM_HOST, DRUM_PORT))
        drum_sock.sendall(data)
        receipt = drum_sock.recv(64).decode("utf-8").strip()
        drum_sock.close()

        print("RELAY: drum replied:", receipt)
        conn.sendall(receipt.encode("utf-8"))
        conn.close()


if __name__ == "__main__":
    main()
