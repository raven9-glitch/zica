HEX = "0123456789abcdef"
def normalize(code):
    return "".join(c for c in str(code).lower() if c in HEX)
def short(code):
    return normalize(code)[:8].upper()
def resolve(engine, stored):
    s = normalize(stored)
    if not s: return None
    try: peers = engine.get_peers()
    except Exception: return None
    for dh, info in peers.items():
        if normalize(dh) == s: return dh
        if isinstance(info, dict) and normalize(info.get("identity_hash", "")) == s: return dh
    return None
