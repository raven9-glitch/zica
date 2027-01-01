"""Sneakernet: Export/import bundles via USB."""
import sqlite3
import json
import os
from datetime import datetime

ZICA_DIR = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica")
OUTBOX_DB = os.path.join(ZICA_DIR, "outbox.db")

def export_bundles(export_path):
    """Export all pending bundles to a JSON file."""
    if not os.path.exists(OUTBOX_DB):
        print("SNEAKERNET: No outbox database yet.")
        return 0
    conn = sqlite3.connect(OUTBOX_DB)
    cursor = conn.execute("SELECT id, to_hash, text, status FROM outbox WHERE status = ?", ("sent",))
    bundles = [{"id": r[0], "to_hash": r[1], "text": r[2], "status": r[3]} for r in cursor]
    conn.close()
    with open(export_path, "w") as f:
        json.dump({"exported_at": datetime.now().isoformat(), "bundles": bundles}, f)
    print("SNEAKERNET: Exported " + str(len(bundles)) + " bundles to " + export_path)
    return len(bundles)

def import_bundles(import_path):
    """Import bundles from a JSON file."""
    if not os.path.exists(import_path):
        print("SNEAKERNET: File not found: " + import_path)
        return 0
    with open(import_path, "r") as f:
        data = json.load(f)
    bundles = data.get("bundles", [])
    conn = sqlite3.connect(OUTBOX_DB)
    for b in bundles:
        conn.execute("INSERT OR IGNORE INTO outbox (id, to_hash, text, status) VALUES (?, ?, ?, ?)",
                     (b["id"], b["to_hash"], b["text"], b["status"]))
    conn.commit()
    conn.close()
    print("SNEAKERNET: Imported " + str(len(bundles)) + " bundles from " + import_path)
    return len(bundles)
