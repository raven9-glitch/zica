import os, time
from kivy.app import App
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
import identity, contacts, outbox, config, routing
NL = chr(10)
FLAG = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica", "onboard_v2_done")
ENGINE = None
def should_show():
    return not os.path.exists(FLAG)
def mark_done():
    os.makedirs(os.path.dirname(FLAG), exist_ok=True)
    open(FLAG, "w").write(str(time.time()))
    print("ONBOARD: done flag written")
def A():
    return App.get_running_app()
def L(text, size="12sp", muted=False, h=None, bold=False):
    a = A()
    w = Label(text=str(text), font_size=size, halign="center", valign="middle", color=a.theme_muted if muted else a.theme_text, bold=bold)
    if h:
        w.size_hint_y = None
        w.height = h
    return w
def B(text, cb, primary=False, h=46):
    a = A()
    w = Button(text=str(text), size_hint_y=None, height=h, background_normal="", background_color=a.theme_primary if primary else a.theme_surface, color=[1,1,1,1] if primary else a.theme_text, bold=True, font_size="12sp")
    w.bind(on_press=cb)
    return w
DISCLAIMER = "ZICA has no server and no account." + NL + "Your keys live only on this phone." + NL + "There is NO password reset." + NL + "Lose the phone = lose the identity." + NL + "Verify codes in person before trusting." + NL + "Messages wait on your device until delivered."
class NearbyV2(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.mode = str(config.get("nearby_mode", "ALL") or "ALL")
        box = BoxLayout(orientation="vertical", padding=12, spacing=8)
        self.head = BoxLayout(size_hint_y=None, height=44, spacing=8)
        self.info = BoxLayout(orientation="vertical", size_hint_y=None, height=78, spacing=1)
        self.trow = BoxLayout(size_hint_y=None, height=44, spacing=6)
        self.sc = ScrollView()
        self.col = BoxLayout(orientation="vertical", spacing=6, size_hint_y=None)
        self.col.bind(minimum_height=self.col.setter("height"))
        self.sc.add_widget(self.col)
        for w in (self.head, self.info, self.trow, self.sc):
            box.add_widget(w)
        self.add_widget(box)
    def on_pre_enter(self, *a):
        self.refresh()
        self._ev = None
    def on_leave(self, *a):
        ev = getattr(self, "_ev", None)
        if ev:
            ev.cancel()
            self._ev = None
    def cycle(self, *a):
        order = ["ALL", "NEAR", "PAIRED"]
        i = order.index(self.mode) if self.mode in order else 0
        self.mode = order[(i + 1) % 3]
        config.set("nearby_mode", self.mode)
        self.refresh()
    def collect(self):
        peers = {}
        try:
            peers = ENGINE.get_peers() if ENGINE else {}
        except Exception as e:
            print("NEARBY: peers error", e)
        near = set()
        for dh, inf in peers.items():
            near.add(routing.normalize(dh))
            if isinstance(inf, dict):
                near.add(routing.normalize(inf.get("identity_hash", "")))
        out = []
        seen = set()
        try: crows = contacts.get_contacts()
        except Exception: crows = []
        for r in crows:
            h, nm, pr, bl = r[0], r[1], r[2], r[3]
            n = routing.normalize(h)
            seen.add(n)
            out.append({"name": nm, "hash": h, "near": n in near, "paired": True, "blocked": bool(bl)})
        for dh, inf in peers.items():
            ih = inf.get("identity_hash", dh) if isinstance(inf, dict) else dh
            n = routing.normalize(ih)
            if n in seen: continue
            seen.add(n)
            out.append({"name": routing.short(ih), "hash": ih, "near": True, "paired": False, "blocked": False})
        if self.mode == "NEAR": out = [x for x in out if x["near"]]
        elif self.mode == "PAIRED": out = [x for x in out if x["paired"]]
        return out, len(peers), len(crows)
    def refresh(self, *a):
        items, npeers, ncontacts = self.collect()
        if getattr(self, "_last_count", -1) == len(items) and getattr(self, "_last_mode", "") == self.mode:
            return
        self._last_count = len(items)
        self._last_mode = self.mode
        try: q = len(outbox.get_pending())
        except Exception: q = 0
        code = ""
        try: code = str(getattr(ENGINE, "my_code", "") or "")
        except Exception: pass
        self.head.clear_widgets()
        self.head.add_widget(L("Nearby", "17sp", h=40, bold=True))
        self.head.add_widget(L(str(len(items)) + " shown", "11sp", muted=True, h=40))
        self.info.clear_widgets()
        self.info.add_widget(L("My code: " + routing.short(code), "10sp", muted=True, h=18))
        self.info.add_widget(L("Radio: live   Announced peers: " + str(npeers), "10sp", muted=True, h=18))
        self.info.add_widget(L("Paired: " + str(ncontacts) + "   Queued msgs: " + str(q), "10sp", muted=True, h=18))
        self.info.add_widget(L("NEAR = reachable now   QUEUED = held", "9sp", muted=True, h=16))
        self.trow.clear_widgets()
        self.trow.add_widget(B("Show: " + self.mode, self.cycle, primary=True, h=42))
        self.trow.add_widget(B("Refresh", self.refresh, h=42))
        self.col.clear_widgets()
        if not items:
            self.col.add_widget(L("No one here yet." + NL + "Turn on hotspot, or pair someone.", "12sp", muted=True, h=70))
        for it in items:
            tag = "BLOCKED" if it["blocked"] else ("NEAR" if it["near"] else "QUEUED")
            label = str(it["name"]) + "   " + routing.short(it["hash"]) + "   [" + tag + "]"
            self.col.add_widget(B(label, self.mk(it), primary=it["near"], h=54))
    def mk(self, item):
        def cb(x):
            self.open_chat(item)
        return cb
    def open_chat(self, item):
        sm = self.manager
        if not sm.has_screen("chat_detail"):
            print("NEARBY: chat_detail missing")
            return
        scr = sm.get_screen("chat_detail")
        try:
            scr.load_contact(item["name"], item["hash"])
        except Exception as e:
            print("NEARBY: load_contact failed", e)
            return
        sm.current = "chat_detail"
class OnboardV2(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.step = 0
        self.box = BoxLayout(orientation="vertical", padding=18, spacing=10)
        self.add_widget(self.box)
    def on_pre_enter(self, *a):
        self.step = 0
        self.draw()
    def nxt(self, *a):
        self.step += 1
        if self.step > 2:
            mark_done()
            self.manager.current = "nearby"
            return
        self.draw()
    def draw(self):
        self.box.clear_widgets()
        code = ""
        try: code = identity.get_code(identity.load_identity())
        except Exception as e: print("ONBOARD: identity error", e)
        if self.step == 0:
            self.box.add_widget(L("ZICA", "30sp", h=54, bold=True))
            self.box.add_widget(L("Zero Internet Chat App", "14sp", h=26))
            self.box.add_widget(L("Messages without internet." + NL + "Hotspot, Bluetooth, radio.", "12sp", muted=True, h=54))
            self.box.add_widget(L("Developed by RSSA Ltd", "11sp", muted=True, h=24))
            self.box.add_widget(B("Continue", self.nxt, primary=True))
        elif self.step == 1:
            self.box.add_widget(L("Your identity", "18sp", h=30, bold=True))
            self.box.add_widget(L(code, "10sp", h=46))
            self.box.add_widget(B("Copy my code", lambda x: Clipboard.copy(code), h=42))
            self.box.add_widget(L(DISCLAIMER, "11sp", h=150))
            self.box.add_widget(B("I understand", self.nxt, primary=True))
        else:
            self.box.add_widget(L("Pair in person", "18sp", h=30, bold=True))
            self.box.add_widget(L("Meet the person. Open Profile." + NL + "Exchange full 32-character codes." + NL + "Then save each other.", "12sp", muted=True, h=86))
            self.box.add_widget(L("You can pair later from Profile.", "11sp", muted=True, h=24))
            self.box.add_widget(B("Start using ZICA", self.nxt, primary=True))
def chat_load(self, name, hash_code):
    self.current_name = name
    self.current_hash = hash_code
    a = A()
    self.header.clear_widgets()
    bk = Button(text="<", size_hint_x=0.14, background_normal="", background_color=a.theme_surface, color=a.theme_text, bold=True)
    bk.bind(on_press=lambda x: setattr(self.manager, "current", "nearby"))
    self.header.add_widget(bk)
    self.header.add_widget(L(str(name) + NL + routing.short(hash_code), "13sp", h=44, bold=True))
    dest = routing.resolve(ENGINE, hash_code)
    self.header.add_widget(L("NEAR" if dest else "QUEUED", "11sp", h=44, bold=True))
    self.refresh_msgs()
def chat_refresh(self, *a):
    h = getattr(self, "current_hash", "")
    if not h: return
    try: rows = outbox.get_history(h)
    except Exception as e:
        print("CHAT: history error", e)
        return
    if len(rows) == len(self.msg_list.children): return
    self.msg_list.clear_widgets()
    for mid, text, status, created, direction in rows:
        me = (direction == "out")
        row = BoxLayout(orientation="vertical", size_hint_y=None, height=54, padding=4)
        who = "ME" if me else "THEM"
        row.add_widget(L(who + "  " + str(status) + "  " + time.strftime("%H:%M", time.localtime(created)), "9sp", muted=True, h=16))
        row.add_widget(L(text, "12sp", h=34, bold=me))
        self.msg_list.add_widget(row)
def chat_send(self, *a):
    text = self.txt_input.text.strip()
    h = getattr(self, "current_hash", "")
    if not text or not h: return
    dest = routing.resolve(ENGINE, h)
    if dest:
        try: ENGINE.send_message(dest, text)
        except Exception as e:
            print("CHAT: send error", e)
            outbox.queue_message(h, text)
    else:
        outbox.queue_message(h, text)
        print("CHAT: queued, peer not announced")
    self.txt_input.text = ""
    self.refresh_msgs()
def chat_enter(self, *a):
    self._ev2 = None
def chat_leave(self, *a):
    ev = getattr(self, "_ev2", None)
    if ev:
        ev.cancel()
        self._ev2 = None
def apply(mod):
    global ENGINE
    res = []
    try:
        ENGINE = mod.engine
        res.append("engine ok")
    except Exception as e: res.append("engine FAIL")
    for nm, ob in (("NearbyScreen", NearbyV2), ("OnboardingScreen", OnboardV2)):
        try:
            setattr(mod, nm, ob)
            res.append(nm + " ok")
        except Exception as e: res.append(nm + " FAIL")
    try:
        mod.should_show_onboarding = should_show
        res.append("flag ok")
    except Exception as e: res.append("flag FAIL")
    try:
        C = mod.ChatDetailScreen
        C.load_contact = chat_load
        C.refresh_msgs = chat_refresh
        C.chat_refresh = chat_refresh

        C.send_msg = chat_send
        C.on_pre_enter = chat_enter
        C.on_leave = chat_leave
        res.append("chat ok")
    except Exception as e: res.append("chat FAIL " + str(e))
    print("SCREENS2: " + " | ".join(res))
