import os, json
_LANG = "en"
_CACHE = {}
_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "locales")
BUILTIN = {
  "en": {"nearby": "Nearby", "chats": "Chats", "board": "Board", "profile": "Profile", "settings": "Settings", "pair": "Pair", "copy": "Copy full code", "no_posts": "No board posts yet."},
  "lg": {"nearby": "Abali kumpi", "chats": "Emboozi", "board": "Olubao", "profile": "Ebikukwatako", "settings": "Entegeka", "pair": "Gatta", "copy": "Koppa koodi", "no_posts": "Tewali biwandiiko."},
  "sw": {"nearby": "Walio karibu", "chats": "Gumzo", "board": "Ubao", "profile": "Wasifu", "settings": "Mipangilio", "pair": "Oanisha", "copy": "Nakili msimbo", "no_posts": "Hakuna machapisho."}
}
def set_lang(code):
    global _LANG
    _LANG = code if code in BUILTIN else "en"
    _CACHE.clear()
def get_lang():
    return _LANG
def _load():
    if _LANG in _CACHE: return _CACHE[_LANG]
    d = dict(BUILTIN.get(_LANG, {}))
    try:
        f = open(os.path.join(_DIR, _LANG + ".json"))
        d.update(json.load(f)); f.close()
    except Exception: pass
    _CACHE[_LANG] = d
    return d
def t(key, default=None):
    d = _load()
    if key in d: return d[key]
    if default is not None: return default
    return BUILTIN["en"].get(key, key)
