import os, json
import sys
if sys.platform == "android":
    ZICA = "/data/user/0/com.rssa.zica.zica/files/.zica"
else:
    ZICA = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica")
CFG = os.path.join(ZICA, "config.json")
def _load():
    if os.path.exists(CFG):
        return json.load(open(CFG))
    return {}
def get(k, d=None):
    return _load().get(k, d)
def set(k, v):
    os.makedirs(ZICA, exist_ok=True)
    data = _load()
    data[k] = v
    json.dump(data, open(CFG, "w"))
