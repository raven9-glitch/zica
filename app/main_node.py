import os
import platform as _plat
_is_android = 'ANDROID_ROOT' in os.environ or 'ANDROID_PRIVATE' in os.environ
if _is_android:
    os.environ["KIVY_GL_BACKEND"] = "sdl2"
    os.environ["KIVY_WINDOW"] = "sdl2"
    os.environ["KIVY_USE_DEFAULTCONFIG"] = "1"
    os.environ["EGL_KHR_create_context_no_error"] = "1"
    os.environ["SDL_VIDEODRIVER"] = "android"

"""ZICA Full UI — every screen wired to real data."""
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.core.window import Window
from kivy.core.clipboard import Clipboard
from kivy.lang import Builder
from kivy.properties import ListProperty, StringProperty, NumericProperty, BooleanProperty
from kivy.clock import Clock
import sys, os, time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "core"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import identity, contacts, outbox, mesh_engine, routing
import crash_logger, guards, version_check, sneakernet, profile, config, security, chatops, directory, metrics
from ui.onboarding import OnboardingScreen, should_show_onboarding
from transports import lora

Builder.load_string("""
<PulsingDot>:
    size_hint: [None, None]
    size: [8, 8]
    canvas:
        Color:
            rgba: [0.24, 0.86, 0.52, app.pulse_alpha]
        Ellipse:
            pos: self.pos
            size: self.size

<Avatar>:
    initial: "A"
    bg_color: [1, 0.541, 0, 1]
    size_hint: [None, None]
    size: [40, 40]
    canvas:
        Color:
            rgba: self.bg_color
        Ellipse:
            pos: self.pos
            size: self.size
    Label:
        text: root.initial
        font_size: '16sp'
        bold: True
        color: [1, 1, 1, 1]
        pos_hint: {'center_x': 0.5, 'center_y': 0.5}

<Pill>:
    bg_color: [1, 0.541, 0, 1]
    size_hint: [None, None]
    height: 22
    padding: [8, 0]
    font_size: '9sp'
    bold: True
    color: [1, 1, 1, 1]
    canvas.before:
        Color:
            rgba: self.bg_color
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [11,]

<SignalBars>:
    strength: 3
    size_hint: [None, None]
    size: [20, 14]
    canvas:
        Color:
            rgba: [0.24, 0.86, 0.52, 1] if self.strength >= 1 else [0.24, 0.86, 0.52, 0.3]
        Rectangle:
            pos: [self.x, self.y]
            size: [3, 4]
        Color:
            rgba: [0.24, 0.86, 0.52, 1] if self.strength >= 2 else [0.24, 0.86, 0.52, 0.3]
        Rectangle:
            pos: [self.x + 5, self.y + 4]
            size: [3, 7]
        Color:
            rgba: [0.24, 0.86, 0.52, 1] if self.strength >= 3 else [0.24, 0.86, 0.52, 0.3]
        Rectangle:
            pos: [self.x + 10, self.y + 8]
            size: [3, 10]
        Color:
            rgba: [0.24, 0.86, 0.52, 1] if self.strength >= 4 else [0.24, 0.86, 0.52, 0.3]
        Rectangle:
            pos: [self.x + 15, self.y + 11]
            size: [3, 13]

<MDBubble>:
    is_me: True
    orientation: 'vertical'
    size_hint_x: 0.75
    size_hint_y: None
    height: self.minimum_height
    padding: [10, 10]
    spacing: 4
    canvas.before:
        Color:
            rgba: app.theme_bubble_me if self.is_me else app.theme_surface_variant
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [12, 12, 4, 12] if self.is_me else [12, 12, 12, 4]

<MDSwitch>:
    is_on: False
    size_hint: [None, None]
    size: [40, 22]
    canvas:
        Color:
            rgba: app.theme_primary if self.is_on else app.theme_outline
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [11,]
        Color:
            rgba: [1, 1, 1, 1]
        Ellipse:
            pos: [self.x + 21, self.y + 3] if self.is_on else [self.x + 3, self.y + 3]
            size: [16, 16]
""")

class PulsingDot(Widget): pass
class Avatar(Widget):
    initial = StringProperty("A")
    bg_color = ListProperty([1, 0.541, 0, 1])
class Pill(Label):
    bg_color = ListProperty([1, 0.541, 0, 1])
class SignalBars(Widget):
    strength = NumericProperty(3)
class MDBubble(BoxLayout):
    is_me = BooleanProperty(True)
class MDSwitch(Widget):
    is_on = BooleanProperty(False)

engine = mesh_engine.MeshEngine()

def get_peer_list():
    try:
        peers = engine.get_peers()
        result = []
        for dest_hash, info in peers.items():
            name = info.get("name", dest_hash[:8]) if isinstance(info, dict) else str(dest_hash)[:8]
            result.append({
                "name": name,
                "code": dest_hash[:8],
                "place": "",
                "dist": "",
                "tag": "NEW",
                "color": [1, 0.541, 0, 1],
                "strength": 3,
                "destination_hash": dest_hash,
            })
        return result
    except Exception:
        return []

def get_contacts_list():
    try:
        out = []
        for row in contacts.get_contacts():
            h, name, paired, blocked = row
            if blocked:
                continue
            out.append({"name": name, "code": h[:8], "hash": h, "paired": bool(paired)})
        return out
    except Exception:
        return []

def get_threads_list():
    try:
        return outbox.get_threads()
    except Exception:
        return []

def get_outbox_rows():
    try:
        return outbox.get_pending()
    except Exception:
        return []

def now_str(ts):
    try:
        return time.strftime("%H:%M", time.localtime(ts))
    except Exception:
        return ""

class ZicaNodeApp(App):
    pulse_alpha = NumericProperty(1.0)
    current_theme = StringProperty('light')
    theme_bg = ListProperty([1, 1, 1, 1])
    theme_surface = ListProperty([0.957, 0.965, 0.980, 1])
    theme_surface_variant = ListProperty([0.918, 0.941, 0.973, 1])
    theme_outline = ListProperty([0.847, 0.878, 0.925, 1])
    theme_text = ListProperty([0.039, 0.059, 0.094, 1])
    theme_muted = ListProperty([0.290, 0.353, 0.447, 1])
    theme_primary = ListProperty([1, 0.541, 0, 1])
    theme_bubble_me = ListProperty([1, 0.541, 0, 1])

    def build(self):
        Window.clearcolor = self.theme_bg
        Clock.schedule_interval(self.pulse_dot, 0.8)
        self.sm = ScreenManager()
        if should_show_onboarding():
            self.sm.add_widget(OnboardingScreen(name="onboarding"))
        if not screens3.accepted():
            self.sm.add_widget(DisclaimerScreen(name="disclaimer"))
        self.sm.add_widget(NearbyScreen(name="nearby"))
        self.sm.add_widget(ChatsScreen(name="chats"))
        self.sm.add_widget(StatusScreen(name="status"))
        self.sm.add_widget(ChatDetailScreen(name="chat_detail"))
        self.sm.add_widget(ProfileScreen(name="profile"))
        self.sm.add_widget(SettingsScreen(name="settings"))
        self.sm.add_widget(PairScreen(name="pair"))
        self.sm.current = ("disclaimer" if not screens3.accepted() else ("onboarding" if should_show_onboarding() else "nearby"))
        root = BoxLayout(orientation="vertical")
        root.add_widget(self.sm)
        root.add_widget(TabBar(self.sm))
        # auto-refresh nearby every 3s
        # DISABLED: Clock.schedule_interval
        return root

    def refresh_nearby(self, dt):
        try:
            self.sm.get_screen("nearby").refresh()
        except Exception:
            pass

    def on_start(self):
        crash_logger.install_crash_handler()
        lora.init_lora()
        try:
            engine.start()
        except Exception as e:
            print("ENGINE: start failed:", e)
        try:
            if os.environ.get('ANDROID_PRIVATE'):
                from android.permissions import request_permissions, Permission
                request_permissions([
                    Permission.BLUETOOTH_SCAN,
                    Permission.BLUETOOTH_CONNECT,
                    Permission.BLUETOOTH_ADVERTISE,
                    Permission.ACCESS_FINE_LOCATION,
                    Permission.NEARBY_WIFI_DEVICES,
                ])
                print('PERMISSIONS: requested')
        except Exception as e:
            print('PERMISSIONS: error:', e)

    def pulse_dot(self, dt):
        self.pulse_alpha = 0.2 if self.pulse_alpha == 1.0 else 1.0

    def toggle_theme(self):
        new_theme = 'dark' if self.current_theme == 'light' else 'light'
        self.current_theme = new_theme
        if new_theme == 'dark':
            self.theme_bg = [0.024, 0.035, 0.059, 1]
            self.theme_surface = [0.067, 0.102, 0.169, 1]
            self.theme_surface_variant = [0.094, 0.141, 0.227, 1]
            self.theme_outline = [0.153, 0.208, 0.310, 1]
            self.theme_text = [0.957, 0.937, 0.898, 1]
            self.theme_muted = [0.561, 0.635, 0.745, 1]
            self.theme_primary = [1, 0.690, 0.125, 1]
            self.theme_bubble_me = [1, 0.690, 0.125, 1]
        else:
            self.theme_bg = [1, 1, 1, 1]
            self.theme_surface = [0.957, 0.965, 0.980, 1]
            self.theme_surface_variant = [0.918, 0.941, 0.973, 1]
            self.theme_outline = [0.847, 0.878, 0.925, 1]
            self.theme_text = [0.039, 0.059, 0.094, 1]
            self.theme_muted = [0.290, 0.353, 0.447, 1]
            self.theme_primary = [1, 0.541, 0, 1]
            self.theme_bubble_me = [1, 0.541, 0, 1]
        Window.clearcolor = self.theme_bg

class TabBar(BoxLayout):
    def __init__(self, sm, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = 0.08
        self.spacing = 0
        app = App.get_running_app()
        tabs = [("nearby","Nearby"),("chats","Chats"),("status","Board"),("profile","Profile"),("settings","Settings")]
        for name, txt in tabs:
            btn = Button(text=txt, background_normal="", background_color=app.theme_bg,
                         color=app.theme_muted, font_size="10sp", bold=True)
            btn.bind(on_press=lambda x, n=name: self.go(sm, n))
            self.add_widget(btn)
    def go(self, sm, name):
        try:
            if sm.has_screen(name):
                sm.current = name
            else:
                print("TABBAR: no screen", name)
        except Exception as e:
            print("TABBAR: error", e)

class NearbyScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation="vertical", padding=15, spacing=10)
        self.sbar = BoxLayout(size_hint_y=0.05, spacing=10)
        self.sbar.add_widget(PulsingDot())
        self.appbar = BoxLayout(size_hint_y=0.1, spacing=10)
        self.scroll = ScrollView()
        self.content = BoxLayout(orientation="vertical", spacing=8, size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))
        self.scroll.add_widget(self.content)
        self.layout.add_widget(self.sbar)
        self.layout.add_widget(self.appbar)
        self.layout.add_widget(self.scroll)
        self.add_widget(self.layout)
        self.refresh()

    def refresh(self):
        app = App.get_running_app()
        self.sbar.clear_widgets()
        self.sbar.add_widget(PulsingDot())
        self.sbar.add_widget(Label(text="RADIO · NO SIM", color=app.theme_muted, font_size="10sp"))
        self.sbar.add_widget(Label(text="84%", color=app.theme_muted, font_size="10sp"))

        peers = get_peer_list()
        contacts_list = get_contacts_list()
        self.appbar.clear_widgets()
        self.appbar.add_widget(Label(text=f"Abali kumpi\n{len(peers)} peers · {len(contacts_list)} paired",
                                      color=app.theme_text, font_size="14sp", bold=True))
        self.appbar.add_widget(Pill(text="RADIO", bg_color=[0.24, 0.86, 0.52, 1]))

        self.content.clear_widgets()

        # paired contacts section
        if contacts_list:
            self.content.add_widget(Label(text="PAIRED", color=app.theme_muted, font_size="10sp", bold=True,
                                           size_hint_y=None, height=24))
            for c in contacts_list:
                row = self._make_row(c, paired=True)
                self.content.add_widget(row)

        # discovered peers section
        if peers:
            self.content.add_widget(Label(text="NEARBY", color=app.theme_muted, font_size="10sp", bold=True,
                                           size_hint_y=None, height=24))
            for p in peers:
                row = self._make_row(p, paired=False)
                self.content.add_widget(row)

        if not peers and not contacts_list:
            self.content.add_widget(Label(text="No one nearby yet.\nTurn on hotspot or pair someone.",
                                           color=app.theme_muted, font_size="12sp", halign="center"))

    def _make_row(self, info, paired=False):
        app = App.get_running_app()
        card = BoxLayout(orientation="horizontal", size_hint_y=None, height=60, spacing=10, padding=5)
        initial = info["name"][0] if info["name"] else "?"
        color = info.get("color", [1, 0.541, 0, 1])
        card.add_widget(Avatar(initial=initial, bg_color=color))
        inner = BoxLayout(orientation="vertical")
        inner.add_widget(Label(text=info["name"], color=app.theme_text, font_size="12sp", bold=True, halign="left"))
        inner.add_widget(Label(text=info["code"], color=app.theme_muted, font_size="10sp", halign="left"))
        card.add_widget(inner)
        if paired:
            card.add_widget(Pill(text="PAIRED", bg_color=[0.24, 0.86, 0.52, 1]))
        else:
            card.add_widget(SignalBars(strength=info.get("strength", 3)))
        # tap -> chat detail
        card.bind(on_touch_down=lambda instance, touch, name=info["name"], hash_val=info.get("hash") or info.get("destination_hash"):
                  self.open_chat(instance, touch, name, hash_val))
        return card

    def open_chat(self, instance, touch, name, hash_val):
        if not hash_val:
            return
        if instance.collide_point(touch.x, touch.y):
            sm = self.manager
            chat = sm.get_screen("chat_detail")
            chat.load_contact(name, hash_val)
            sm.current = "chat_detail"

class ChatsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation="vertical", padding=15, spacing=10)
        self.sbar = BoxLayout(size_hint_y=0.05, spacing=10)
        self.appbar = BoxLayout(size_hint_y=0.1, spacing=10)
        self.scroll = ScrollView()
        self.content = BoxLayout(orientation="vertical", spacing=8, size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))
        self.scroll.add_widget(self.content)
        self.layout.add_widget(self.sbar)
        self.layout.add_widget(self.appbar)
        self.layout.add_widget(self.scroll)
        self.add_widget(self.layout)
        self.refresh()

    def refresh(self):
        app = App.get_running_app()
        self.sbar.clear_widgets()
        self.sbar.add_widget(PulsingDot())
        self.sbar.add_widget(Label(text="RADIO · NO SIM", color=app.theme_muted, font_size="10sp"))
        threads = get_threads_list()
        self.appbar.clear_widgets()
        self.appbar.add_widget(Label(text=f"Emboozi\n{len(threads)} conversations",
                                      color=app.theme_text, font_size="14sp", bold=True))
        self.appbar.add_widget(Pill(text="MESH", bg_color=[0.118, 0.565, 1, 1]))
        self.content.clear_widgets()
        if not threads:
            self.content.add_widget(Label(text="No chats yet.\nPair someone or send a message.",
                                           color=app.theme_muted, font_size="12sp", halign="center"))
            return
        contacts_map = {c["hash"]: c["name"] for c in get_contacts_list()}
        for h, last_text, last_time, count in threads:
            name = contacts_map.get(h, h[:8])
            row = BoxLayout(orientation="horizontal", size_hint_y=None, height=60, spacing=10, padding=5)
            row.add_widget(Avatar(initial=name[0] if name else "?", bg_color=[1, 0.541, 0, 1]))
            inner = BoxLayout(orientation="vertical")
            inner.add_widget(Label(text=name, color=app.theme_text, font_size="12sp", bold=True, halign="left"))
            inner.add_widget(Label(text=last_text[:40], color=app.theme_muted, font_size="10sp", halign="left"))
            row.add_widget(inner)
            row.add_widget(Label(text=now_str(last_time), color=app.theme_muted, font_size="9sp"))
            row.bind(on_touch_down=lambda instance, touch, name=name, h=h:
                     self.open_chat(instance, touch, name, h))
            self.content.add_widget(row)

    def open_chat(self, instance, touch, name, h):
        if instance.collide_point(touch.x, touch.y):
            chat = self.manager.get_screen("chat_detail")
            chat.load_contact(name, h)
            self.manager.current = "chat_detail"

class StatusScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=15, spacing=10)
        app = App.get_running_app()
        sbar = BoxLayout(size_hint_y=0.05, spacing=10)
        sbar.add_widget(PulsingDot())
        sbar.add_widget(Label(text="RADIO · NO SIM", color=app.theme_muted, font_size="10sp"))
        layout.add_widget(sbar)
        appbar = BoxLayout(size_hint_y=0.1, spacing=10)
        appbar.add_widget(Label(text="Network Status\nmesh health", color=app.theme_text, font_size="14sp", bold=True))
        appbar.add_widget(Pill(text="LIVE", bg_color=[0.24, 0.86, 0.52, 1]))
        layout.add_widget(appbar)
        scroll = ScrollView()
        content = BoxLayout(orientation="vertical", spacing=8, size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        peers = get_peer_list()
        contacts_list = get_contacts_list()
        rows = get_outbox_rows()
        try:
            my_code = engine.my_code[:8] if engine.my_code else "loading"
        except Exception:
            my_code = "loading"
        sections = [
            ("RADIO", f"● LIVE · code {my_code}"),
            ("PEERS", f"{len(peers)} nearby" if peers else "none yet"),
            ("CONTACTS", f"{len(contacts_list)} paired"),
            ("OUTBOX", f"{len(rows)} pending" if rows else "empty"),
            ("DRUMS", "waiting"),
            ("TRANSPORTS", "Bluetooth · Wi-Fi · LoRa: no config"),
        ]
        for label, value in sections:
            row = BoxLayout(orientation="horizontal", size_hint_y=None, height=44, spacing=10, padding=5)
            row.add_widget(Label(text=label, color=app.theme_muted, font_size="10sp", bold=True, size_hint_x=0.35))
            row.add_widget(Label(text=value, color=app.theme_text, font_size="11sp", size_hint_x=0.65))
            content.add_widget(row)
        scroll.add_widget(content)
        layout.add_widget(scroll)
        self.add_widget(layout)

class ChatDetailScreen(Screen):
    def refresh_msgs(self, *a):
        if hasattr(self, "txt_input") and self.txt_input.focus:
            return  # Skip redraw while typing
        if not getattr(self, 'current_hash', ''): return
        app = App.get_running_app()
        try: rows = outbox.get_history(self.current_hash)
        except Exception as e:
            print('CHAT: history error', e)
            return
        if len(rows) == len(self.msg_list.children): return
        self.msg_list.clear_widgets()
        for mid, text, status, created, direction in rows:
            is_me = (direction == 'out')
            b = MDBubble(is_me=is_me)
            b.add_widget(Label(text=text, color=[1,1,1,1] if is_me else app.theme_text, font_size='12sp', size_hint_y=None, height=30))
            meta = (status + ' ' + now_str(created)) if is_me else now_str(created)
            b.add_widget(Label(text=meta, color=[1,1,1,0.8] if is_me else app.theme_muted, font_size='9sp', size_hint_y=None, height=14))
            self.msg_list.add_widget(b)

    def on_leave(self, *a):
        ev = getattr(self, '_ev', None)
        if ev:
            ev.cancel()
            self._ev = None

    def on_pre_enter(self, *a):
        self._ev = None

    def go_back(self, *a):
        self.manager.current = 'chats'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_hash = ""
        layout = BoxLayout(orientation="vertical")
        app = App.get_running_app()
        sbar = BoxLayout(size_hint_y=0.05, spacing=10)
        sbar.add_widget(PulsingDot())
        sbar.add_widget(Label(text="RADIO · NO SIM", color=app.theme_muted, font_size="10sp"))
        layout.add_widget(sbar)
        self.header = BoxLayout(size_hint_y=0.1, spacing=10)
        self.header.add_widget(Label(text="Chat", color=app.theme_text, font_size="14sp", bold=True))
        self.header.add_widget(Pill(text="FAR", bg_color=[1, 0.690, 0.125, 1]))
        layout.add_widget(self.header)
        self.msg_area = ScrollView()
        self.msg_list = BoxLayout(orientation="vertical", spacing=8, size_hint_y=None, padding=10)
        self.msg_list.bind(minimum_height=self.msg_list.setter("height"))
        self.msg_area.add_widget(self.msg_list)
        self.input_row = BoxLayout(size_hint_y=0.1, spacing=5, padding=5)
        self.txt_input = TextInput(hint_text="Write message...", background_color=app.theme_surface,
                                   foreground_color=app.theme_text, multiline=False)
        self.send_btn = Button(text=">", background_normal="", background_color=app.theme_primary,
                               color=[1, 1, 1, 1], bold=True, size_hint_x=0.15)
        self.send_btn.bind(on_press=self.send_msg)
        self.input_row.add_widget(self.txt_input)
        self.input_row.add_widget(self.send_btn)
        layout.add_widget(self.msg_area)
        layout.add_widget(self.input_row)
        self.add_widget(layout)

    def load_contact(self, name, hash_code):
        self.current_name = name
        self.current_hash = hash_code
        app = App.get_running_app()
        self.header.clear_widgets()
        back = Button(text='<', size_hint_x=0.15, background_normal='', background_color=app.theme_surface, color=app.theme_text, bold=True)
        back.bind(on_press=self.go_back)
        self.header.add_widget(back)
        self.header.add_widget(Label(text=name + chr(10) + hash_code[:8], color=app.theme_text, font_size='13sp', bold=True))
        dest = routing.resolve(engine, hash_code)
        tag = 'NEAR' if dest else 'QUEUED'
        col = [0.24, 0.86, 0.52, 1] if dest else [1, 0.690, 0.125, 1]
        self.header.add_widget(Pill(text=tag, bg_color=col))
        self.msg_list.clear_widgets()
        self.refresh_msgs()

    def send_msg(self, instance):
        text = self.txt_input.text.strip()
        if not text or not self.current_hash: return
        dest = routing.resolve(engine, self.current_hash)
        if dest:
            try: engine.send_message(dest, text)
            except Exception as e:
                print('CHAT: send error', e)
                outbox.queue_message(self.current_hash, text)
        else:
            outbox.queue_message(self.current_hash, text)
            print('CHAT: peer not reachable yet - queued')
        self.txt_input.text = ''
        self.refresh_msgs()

class ProfileScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation="vertical", padding=20, spacing=15)
        self.add_widget(self.layout)
        self.refresh()

    def refresh(self):
        app = App.get_running_app()
        self.layout.clear_widgets()
        code = ''
        try: code = str(engine.my_code or '')
        except Exception: code = ''
        name = str(config.get('display_name', 'Me') or 'Me')
        initial = name[0].upper() if name else 'M'
        self.layout.add_widget(Avatar(initial=initial, bg_color=app.theme_primary, size=[80, 80]))
        self.layout.add_widget(Label(text=name, color=app.theme_text, font_size='20sp', bold=True, size_hint_y=None, height=34))
        self.layout.add_widget(Label(text='MY CODE - share all 32 characters', color=app.theme_muted, font_size='10sp', size_hint_y=None, height=20))
        self.layout.add_widget(Label(text=code, color=app.theme_text, font_size='11sp', halign='center', size_hint_y=None, height=44))
        try:
            th = get_threads_list()
            cl = get_contacts_list()
            st = BoxLayout(spacing=10, size_hint_y=None, height=50)
            st.add_widget(Label(text=str(len(th)) + chr(10) + 'Chats', color=app.theme_text, font_size='12sp', bold=True, halign='center'))
            st.add_widget(Label(text=str(len(cl)) + chr(10) + 'Contacts', color=app.theme_text, font_size='12sp', bold=True, halign='center'))
            self.layout.add_widget(st)
        except Exception: pass
        ni = TextInput(hint_text='Your name', text=name, multiline=False, size_hint_y=None, height=44, background_color=app.theme_surface, foreground_color=app.theme_text)
        self.layout.add_widget(ni)
        sv = Button(text='Save name', size_hint_y=None, height=44, background_normal='', background_color=app.theme_surface, color=app.theme_text)
        sv.bind(on_press=lambda x: (config.set('display_name', ni.text.strip() or 'Me'), self.refresh()))
        self.layout.add_widget(sv)
        cp = Button(text='Copy full code', size_hint_y=None, height=44, background_normal='', background_color=app.theme_primary, color=[1,1,1,1], bold=True)
        cp.bind(on_press=lambda x: Clipboard.copy(code))
        self.layout.add_widget(cp)
        pr = Button(text='Pair with someone', size_hint_y=None, height=44, background_normal='', background_color=app.theme_surface, color=app.theme_text)
        pr.bind(on_press=lambda x: setattr(self.manager, 'current', 'pair'))
        self.layout.add_widget(pr)
        self.layout.add_widget(Label(text='Backup: copy the identity file from app storage. There is no password reset.', color=app.theme_muted, font_size='9sp', halign='center', size_hint_y=None, height=40))

class PairScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=20, spacing=15)
        app = App.get_running_app()
        layout.add_widget(Label(text="Pair", color=app.theme_text, font_size="20sp", bold=True))
        try:
            code = engine.my_code[:8] if engine.my_code else "loading"
        except Exception:
            code = "loading"
        layout.add_widget(Label(text=f"Your code:\n{code}", color=app.theme_muted, font_size="12sp", halign="center"))
        layout.add_widget(Label(text="Enter their code to pair:",
                                 color=app.theme_text, font_size="12sp", bold=True))
        self.code_input = TextInput(hint_text="e.g. 7F3A9C21", background_color=app.theme_surface,
                                     foreground_color=app.theme_text, multiline=False)
        layout.add_widget(self.code_input)
        name_input = TextInput(hint_text="Their name", background_color=app.theme_surface,
                               foreground_color=app.theme_text, multiline=False)
        layout.add_widget(name_input)
        pair_btn = Button(text="Pair", background_normal="", background_color=app.theme_primary,
                           color=[1, 1, 1, 1], bold=True, size_hint_y=0.15)
        def do_pair(x):
            code_val = self.code_input.text.strip()
            name_val = name_input.text.strip() or code_val[:8]
            if len(code_val) < 8:
                print("PAIR: code too short")
                return
            try:
                contacts.add_contact(name_val, code_val)
                print("PAIR: added", name_val, "->", code_val[:8])
                self.manager.current = "nearby"
            except Exception as e:
                print("PAIR: failed:", e)
        pair_btn.bind(on_press=do_pair)
        layout.add_widget(pair_btn)
        self.add_widget(layout)

class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=20, spacing=15)
        app = App.get_running_app()
        layout.add_widget(Label(text="Settings", color=app.theme_text, font_size="20sp", bold=True))
        lang_box = BoxLayout(size_hint_y=0.1, spacing=10)
        for lang_code, lang_name in [("en","EN"),("lg","LG"),("sw","SW")]:
            b = Button(text=lang_name, background_color=app.theme_surface, color=app.theme_text)
            b.bind(on_press=lambda x, lc=lang_code: config.set("language", lc))
            lang_box.add_widget(b)
        layout.add_widget(lang_box)
        switch_row = BoxLayout(size_hint_y=0.1, spacing=10)
        switch_row.add_widget(Label(text="Radio Only", color=app.theme_text))
        sw = MDSwitch()
        sw.is_on = bool(config.get("radio_only", False))
        sw.bind(on_touch_down=lambda instance, touch, s=sw: self.toggle_radio(s, touch))
        switch_row.add_widget(sw)
        layout.add_widget(switch_row)
        theme_btn = Button(text="Toggle Theme (Light/Dark)", background_normal="",
                            background_color=app.theme_primary, color=[1, 1, 1, 1], bold=True, size_hint_y=0.1)
        theme_btn.bind(on_press=lambda x: app.toggle_theme())
        layout.add_widget(theme_btn)
        layout.add_widget(Label(text="ZICA v0.1 · RSSA Ltd", color=app.theme_muted, font_size="12sp"))
        self.add_widget(layout)

    def toggle_radio(self, sw, touch):
        if sw.collide_point(touch.x, touch.y):
            sw.is_on = not sw.is_on
            try:
                config.set("radio_only", bool(sw.is_on))
                print("SETTINGS: radio_only =", sw.is_on)
            except Exception as e:
                print("SETTINGS: error:", e)

try:
    import ui_wire
    ui_wire.apply(sys.modules[__name__])
except Exception as _we:
    print("WIRE: skipped", _we)

try:
    import screens2
    screens2.apply(sys.modules[__name__])
except Exception as _s2:
    print("SCREENS2: load failed", _s2)

try:
    import screens3
    screens3.apply(sys.modules[__name__])
except Exception as _s3:
    print("SCREENS3: load failed", _s3)

if __name__ == "__main__":
    ZicaNodeApp().run()
