"""LoRa transport: RNode interface for long-range text."""
import os

LORA_CONFIG = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica", "lora_config")

def init_lora():
    """Initialize LoRa if config exists."""
    if not os.path.exists(LORA_CONFIG):
        print("LORA: No config found. Skipping.")
        return None
    with open(LORA_CONFIG, "r") as f:
        config = f.read().strip()
    if not config:
        return None
    parts = config.split()
    if len(parts) != 3:
        print("LORA: Invalid config. Expected: frequency bandwidth txpower")
        return None
    freq, bw, tx = int(parts[0]), int(parts[1]), int(parts[2])
    try:
        import RNS
        rnode = RNS.Interfaces.RNodeInterface.RNodeInterface(
            RNS.Transport, "ZICA LoRa",
            frequency=freq, bandwidth=bw, txpower=tx,
            sf=7, cr=5, id_interval=600, id_callsign="ZICA"
        )
        print(f"LORA: Active on {freq/1e6} MHz")
        return rnode
    except Exception as e:
        print(f"LORA: Init failed: {e}")
        return None

def send_text_only(destination_hash, text):
    """Send text-only message over LoRa (max 200 bytes)."""
    if len(text) > 200:
        print("LORA: Text too long (max 200 bytes)")
        return False
    print(f"LORA: Would send {len(text)} bytes to {destination_hash[:8]}")
    return True
