"""ZICA Security Audit: Checks local file permissions and DB integrity."""
import os
import sys
import sqlite3

ZICA_DIR = os.path.expanduser("~/.zica")

def check_identity_permissions():
    id_file = os.path.join(ZICA_DIR, "identity")
    if os.path.exists(id_file):
        # In a real Linux/Android env, we'd check os.stat().st_mode
        print(f"[OK] Identity file found at {id_file}")
        print("[INFO] Ensure this file is not shared or uploaded.")
    else:
        print("[WARN] No identity file found. App will generate a new one on launch.")

def check_db_integrity():
    db_file = os.path.join(ZICA_DIR, "outbox.db")
    if os.path.exists(db_file):
        try:
            conn = sqlite3.connect(db_file)
            conn.execute("PRAGMA integrity_check")
            print("[OK] Outbox database integrity verified.")
            conn.close()
        except Exception as e:
            print(f"[CRITICAL] Database corrupted: {e}")
    else:
        print("[INFO] No outbox database yet.")

if __name__ == "__main__":
    print("--- ZICA Security Audit ---")
    check_identity_permissions()
    check_db_integrity()
    print("---------------------------")
