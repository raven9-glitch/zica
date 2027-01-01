"""Profile: real local name + identity code + stats."""
import os, json
ZICA = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica")
PF = os.path.join(ZICA, "profile.json")
def _load():
    if os.path.exists(PF):
        return json.load(open(PF))
    return {}
def get_name():
    return _load().get("name", "ZICA User")
def set_name(n):
    os.makedirs(ZICA, exist_ok=True)
    d = _load(); d["name"] = n
    json.dump(d, open(PF, "w"))
def get_code():
    import identity
    return identity.get_code(identity.load_identity())
def stats():
    import contacts
    return {"contacts": len(contacts.get_contacts())}
