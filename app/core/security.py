import os, hashlib
ZICA = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica")
PIN = os.path.join(ZICA, "pin")
def _h(p):
    return hashlib.sha256(p.encode()).hexdigest()
def set_pin(p):
    os.makedirs(ZICA, exist_ok=True)
    if p:
        open(PIN, "w").write(_h(p))
        print("SECURITY: PIN set")
    elif os.path.exists(PIN):
        os.remove(PIN)
def has_pin():
    return os.path.exists(PIN)
def verify(p):
    if not has_pin():
        return True
    return open(PIN).read().strip() == _h(p)
