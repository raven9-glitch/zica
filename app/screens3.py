import os, time
from kivy.app import App
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
import RNS
import routing, drum_client
NL = chr(10)
FLAG = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica", "disclaimer_v1")
DC = None
def accepted():
    return os.path.exists(FLAG)
def mark():
    os.makedirs(os.path.dirname(FLAG), exist_ok=True)
    open(FLAG, "w").write(str(time.time()))
    print("DISCLAIMER: accepted")
def A(): return App.get_running_app()
def L(t, size="12sp", muted=False, h=None, bold=False):
    a = A()
    w = Label(text=str(t), font_size=size, halign="left", valign="middle", color=a.theme_muted if muted else a.theme_text, bold=bold)
    w.bind(size=lambda i, v: setattr(i, "text_size", (i.width - 10, None)))
    if h:
        w.size_hint_y = None
        w.height = h
    return w
def B(t, cb, primary=False, h=50):
    a = A()
    w = Button(text=str(t), size_hint_y=None, height=h, background_normal="", background_color=a.theme_primary if primary else a.theme_surface, color=[1,1,1,1] if primary else a.theme_text, bold=True, font_size="13sp")
    w.bind(on_press=cb)
    return w
P1 = "WHAT ZICA IS" + NL + NL + "Messages that travel without internet." + NL + "Phone to phone over hotspot, Bluetooth or radio." + NL + "A drum (a laptop) can hold messages until the person comes near it." + NL + NL + "No company reads your messages. There is no server."
P2 = "WHAT ZICA CANNOT DO" + NL + NL + "There is NO password reset." + NL + "There is NO account recovery." + NL + "Lose this phone and you lose this identity forever." + NL + "Nobody can restore it for you. Not even RSSA." + NL + NL + "Back up your identity file yourself."
P3 = "PRIVACY AND RADIO" + NL + NL + "Message text is encrypted end to end." + NL + "But nearby devices can see THAT you are transmitting, and your code." + NL + "Radio range is limited. Delivery is not instant." + NL + "A message may wait hours for a drum or a person." + NL + NL + "Verify codes in person. A code you did not verify is a stranger."
P4 = "BEFORE YOU CONTINUE" + NL + NL + "1. I understand there is no recovery." + NL + "2. I will verify codes in person." + NL + "3. I accept that delivery can be delayed." + NL + "4. I use ZICA at my own risk." + NL + NL + "ZICA 0.1 - GPLv3 - RSSA Ltd"
class Disclaimer(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.step = 0
        self.box = BoxLayout(orientation="vertical", padding=16, spacing=10)
        self.add_widget(self.box)
    def on_pre_enter(self, *a):
        self.step = 0
        self.draw()
    def nxt(self, *a):
        self.step += 1
        self.draw()
    def yes(self, *a):
        mark()
        self.manager.current = "nearby"
    def no(self, *a):
        print("DISCLAIMER: declined - closing")
        App.get_running_app().stop()
    def draw(self):
        self.box.clear_widgets()
        pages = [P1, P2, P3, P4]
        self.box.add_widget(L("Step " + str(self.step + 1) + " of 4", "10sp", muted=True, h=20))
        sc = ScrollView()
        inner = BoxLayout(orientation="vertical", size_hint_y=None, padding=4)
        inner.bind(minimum_height=inner.setter("height"))
        txt = L(pages[self.step], "13sp", h=340)
        inner.add_widget(txt)
        sc.add_widget(inner)
        self.box.add_widget(sc)
        if self.step < 3:
            self.box.add_widget(B("Next", self.nxt, primary=True))
        else:
            self.box.add_widget(B("I understand and accept", self.yes, primary=True))
            self.box.add_widget(B("I do not accept - exit", self.no))
def apply(mod):
    global DC
    res = []
    try:
        mod.DisclaimerScreen = Disclaimer
        res.append("disclaimer class ok")
    except Exception as e: res.append("disclaimer FAIL")
    try:
        E = mod.engine
        DC = drum_client.DrumClient(E, mod.outbox)
        orig = E.received_announce
        def wrapped(dh, ident, app_data):
            try: orig(dh, ident, app_data)
            except Exception as e: print("ENGINE: announce wrap", e)
            try:
                if DC.is_drum(ident, dh):
                    DC.note(RNS.hexrep(dh, delimit=False))
            except Exception as e: print("DRUMCLIENT: detect", e)
        E.received_announce = wrapped
        res.append("drum detect ok")
    except Exception as e: res.append("drum detect FAIL " + str(e))
    try:
        C = mod.ChatDetailScreen
        def send_msg(self, *a):
            text = self.txt_input.text.strip()
            h = getattr(self, "current_hash", "")
            if not text or not h: return
            dest = routing.resolve(E, h)
            sent = False
            if dest:
                try: sent = bool(E.send_message(dest, text))
                except Exception as e: print("CHAT: direct fail", e)
            if not sent:
                mod.outbox.queue_message(h, text)
                if DC and DC.store(h, text): print("CHAT: also stored at drum")
                else: print("CHAT: queued on device only")
            self.txt_input.text = ""
            self.refresh_msgs()
        C.send_msg = send_msg
        res.append("chat send ok")
    except Exception as e: res.append("chat send FAIL")
    print("SCREENS3: " + " | ".join(res))
