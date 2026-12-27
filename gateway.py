"""ZICA Gateway: Routes sealed bundles to the right transport.

The Gateway reads bundle HEADERS only (recipient, size, priority).
It never decrypts payloads. It picks the road:
  - small text  -> LoRa
  - image/file  -> Wi-Fi / internet / bus
  - no road     -> hold at Drum, wait
"""
import os
import sys
import time
import sqlite3

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "app", "core"))
import identity
import outbox

ZICA_DIR = os.path.expanduser("~/.zica")
DRUM_DB = os.path.join(ZICA_DIR, "drum.db")

# Transport thresholds
LORA_MAX_BYTES = 200      # LoRa carries text only
WIFI_MAX_BYTES = 5_000_000  # Wi-Fi carries images/files

def init_drum():
    """Create the drum database if it does not exist."""
    os.makedirs(ZICA_DIR, exist_ok=True)
    conn = sqlite3.connect(DRUM_DB)
    conn.execute("CREATE TABLE IF NOT EXISTS bundles ("
                 "id TEXT PRIMARY KEY, to_hash TEXT, size INTEGER,"
                 "priority INTEGER, created REAL, delivered INTEGER DEFAULT 0)")
    conn.commit()
    conn.close()

def pick_transport(size, priority):
    """Pick the right road for a bundle based on size and priority."""
    if size <= LORA_MAX_BYTES:
        return "LORA"
    if size <= WIFI_MAX_BYTES:
        return "WIFI"
    return "BUS"  # physical sneakernet for huge files

def store_bundle(bundle_id, to_hash, size, priority=0):
    """Store a sealed bundle header at the drum."""
    init_drum()
    conn = sqlite3.connect(DRUM_DB)
    conn.execute("INSERT OR IGNORE INTO bundles VALUES (?, ?, ?, ?, ?, 0)",
                 (bundle_id, to_hash, size, priority, time.time()))
    conn.commit()
    conn.close()
    road = pick_transport(size, priority)
    print("GATEWAY: stored " + bundle_id[:8] + " (" + str(size) + " bytes) -> " + road)
    return road

def fetch_bundles(to_hash):
    """Fetch all pending bundles for a recipient."""
    init_drum()
    conn = sqlite3.connect(DRUM_DB)
    rows = conn.execute("SELECT id, size, priority FROM bundles WHERE to_hash = ? AND delivered = 0",
                        (to_hash,)).fetchall()
    conn.close()
    print("GATEWAY: fetch for " + to_hash[:8] + " -> " + str(len(rows)) + " bundle(s)")
    return rows

def mark_delivered(bundle_id):
    """Mark a bundle as delivered (purge from drum)."""
    conn = sqlite3.connect(DRUM_DB)
    conn.execute("DELETE FROM bundles WHERE id = ?", (bundle_id,))
    conn.commit()
    conn.close()
    print("GATEWAY: delivered + purged " + bundle_id[:8])

def run_gateway():
    """Main gateway loop."""
    print("GATEWAY: ZICA Gateway starting...")
    init_drum()
    print("GATEWAY: Drum ready at " + DRUM_DB)
    print("GATEWAY: Transport thresholds: LoRa <= " + str(LORA_MAX_BYTES) + "B, Wi-Fi <= " + str(WIFI_MAX_BYTES) + "B")
    print("GATEWAY: Waiting for bundles...")
    while True:
        time.sleep(5)

if __name__ == "__main__":
    run_gateway()
