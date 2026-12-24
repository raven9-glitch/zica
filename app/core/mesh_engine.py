"""Mesh Engine: Runs Reticulum in the background. Every node is a server."""
import RNS
import time
import threading
import os
import sys
import sqlite3

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from core import identity, outbox

class MeshEngine:
    def __init__(self):
        self.identity = identity.load_identity()
        self.my_code = identity.get_code(self.identity)
        self.destination = None
        self.links = {}
        self.running = False
        self.thread = None

    def start(self):
        print("ENGINE: Starting Reticulum...")
        RNS.Reticulum()
        self.destination = RNS.Destination(
            self.identity, RNS.Destination.IN, RNS.Destination.SINGLE, "zica", "node"
        )
        self.destination.set_link_established_callback(self.link_established)
        print(f"ENGINE: Node active. Code: {self.my_code}")
        self.running = True
        self.thread = threading.Thread(target=self.run_loop, daemon=True)
        self.thread.start()

    def run_loop(self):
        while self.running:
            time.sleep(1)

    def link_established(self, link):
        print("ENGINE: Link established with peer")
        link.set_packet_callback(self.handle_packet)

    def handle_packet(self, data, packet):
        try:
            text = data.decode("utf-8")
            print(f"ENGINE: Received message: {text}")
            # In a real app, we would decrypt and store this
        except Exception as e:
            print(f"ENGINE: Error handling packet: {e}")

    def send_message(self, destination_hash, text):
        print(f"ENGINE: Sending {text} to {destination_hash}")
        # Real Reticulum sending logic goes here
        outbox.queue_message(destination_hash, text)
        return True

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
