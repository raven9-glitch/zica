"""ZICA Full Node: Final Patched Version (Touch Events Fixed)."""
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.core.clipboard import Clipboard
from kivy.uix.widget import Widget
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import ListProperty, StringProperty, NumericProperty, BooleanProperty
from kivy.clock import Clock
import sys, os
_banner_shown = False

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "core"))
import identity, contacts, outbox, mesh_engine
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crash_logger, guards, version_check, sneakernet, profile, config, security, chatops, directory, metrics, profile
from ui.onboarding import OnboardingScreen, should_show_onboarding
from ui.board import BoardWidget
from ui.pin_screen import PinScreen
from ui.board import BoardWidget
from transports import lora

# --- KV Styling (References Python Classes Below) ---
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

<StoryRing>:
    initial: "A"
    bg_color: [1, 0.541, 0, 1]
    size_hint: [None, None]
    size: [50, 50]
    canvas:
        Color:
            rgba: self.bg_color
        Ellipse:
            pos: self.pos
            size: self.size
        Color:
            rgba: app.theme_bg
        Ellipse:
            pos: [self.x + 3, self.y + 3]
            size: [self.size[0] - 6, self.size[1] - 6]
    Label:
        text: root.initial
        font_size: '16sp'
        bold: True
        color: [1, 1, 1, 1]
        pos_hint: {'center_x': 0.5, 'center_y': 0.5}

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

# --- Python Widget Classes (The Fix) ---
class PulsingDot(Widget): pass

class Avatar(Widget):
    initial = StringProperty("A")
    bg_color = ListProperty([1, 0.541, 0, 1])

class Pill(Label):
    bg_color = ListProperty([1, 0.541, 0, 1])

class SignalBars(Widget):
    strength = NumericProperty(3)

class StoryRing(Widget):
    initial = StringProperty("A")
    bg_color = ListProperty([1, 0.541, 0, 1])

class MDBubble(BoxLayout):
    is_me = BooleanProperty(True)

class MDSwitch(Widget):
    is_on = BooleanProperty(False)

# --- Mock Data from HTML ---
PEOPLE = [
    {"name": "Nakato", "place": "Owino", "dist": "40 m", "code": "7F3A·9C21", "tag": "PAIRED", "tag_color": [0.24, 0.86, 0.52, 1], "color": [1, 0.541, 0, 1], "strength": 4},
    {"name": "Mukasa", "place": "Mbarara", "dist": "270 km", "code": "B12D·44A7", "tag": "FAR", "tag_color": [1, 0.690, 0.125, 1], "color": [0.118, 0.565, 1, 1], "strength": 1},
    {"name": "Boda 7", "place": "Kisenyi", "dist": "120 m", "code": "GRP·19", "tag": "GROUP", "tag_color": [0.545, 0.361, 0.965, 1], "color": [0.545, 0.361, 0.965, 1], "strength": 3},
    {"name": "Aisha", "place": "Makerere", "dist": "85 m", "code": "D4E8·19F2", "tag": "NEW", "tag_color": [1, 0.690, 0.125, 1], "color": [0.24, 0.86, 0.52, 1], "strength": 3}
]
STATUS = [
    {"name": "Nakato", "txt": "Tomatoes arriving 2pm", "color": [1, 0.541, 0, 1], "unseen": True},
    {"name": "Boda 7", "txt": "KCCA raiding — hide bikes", "color": [0.545, 0.361, 0.965, 1], "unseen": True},
    {"name": "Aisha", "txt": "Campus Wi-Fi down", "color": [0.24, 0.86, 0.52, 1], "unseen": False},
    {"name": "Mukasa", "txt": "Bus to Mbarara at 3pm", "color": [0.118, 0.565, 1, 1], "unseen": False}
]

engine = mesh_engine.MeshEngine()


def boot_banner():
    global _banner_shown
    if _banner_shown:
        return
    _banner_shown = True
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║   ZICA — Zero Internet Chat App                              ║
    ║   RSSA Ltd                                                   ║
    ║   Offline-first mesh messaging                               ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    print("  [*] Loading identity...")
    print("  [*] Starting Reticulum mesh node...")
    print("  [*] Opening UI...")
    print("  [✓] ZICA ready.\n")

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
        boot_banner()
        Window.clearcolor = self.theme_bg
        crash_logger.install_crash_handler()
        lora.init_lora()
        Clock.schedule_interval(self.pulse_dot, 0.8)
        
        sm = ScreenManager()
        if security.has_pin():
            sm.add_widget(PinScreen(name="pin"))
        if should_show_onboarding():
            sm.add_widget(OnboardingScreen(name="onboarding"))
        sm.add_widget(NearbyScreen(name="nearby"))
        sm.add_widget(ChatsScreen(name="chats"))
        sm.add_widget(StatusScreen(name="status"))
        sm.add_widget(ChatDetailScreen(name="chat_detail"))
        sm.add_widget(ProfileScreen(name="profile"))
        sm.add_widget(SettingsScreen(name="settings"))
        
        root = BoxLayout(orientation="vertical")
        root.add_widget(sm)
        root.add_widget(TabBar(sm))
        return root

    def pulse_dot(self, dt):
        self.pulse_alpha = 0.2 if self.pulse_alpha == 1.0 else 1.0

    def toggle_theme(self):
        new_theme = 'dark' if self.current_theme == 'light' else 'light'
        self.current_theme = new_theme
        if new_theme == 'dark':
            self.theme_bg = [0.024, 0.035, 0.059, 1]; self.theme_surface = [0.067, 0.102, 0.169, 1]
            self.theme_surface_variant = [0.094, 0.141, 0.227, 1]; self.theme_outline = [0.153, 0.208, 0.310, 1]
            self.theme_text = [0.957, 0.937, 0.898, 1]; self.theme_muted = [0.561, 0.635, 0.745, 1]
            self.theme_primary = [1, 0.690, 0.125, 1]; self.theme_bubble_me = [1, 0.690, 0.125, 1]
        else:
            self.theme_bg = [1, 1, 1, 1]; self.theme_surface = [0.957, 0.965, 0.980, 1]
            self.theme_surface_variant = [0.918, 0.941, 0.973, 1]; self.theme_outline = [0.847, 0.878, 0.925, 1]
            self.theme_text = [0.039, 0.059, 0.094, 1]; self.theme_muted = [0.290, 0.353, 0.447, 1]
            self.theme_primary = [1, 0.541, 0, 1]; self.theme_bubble_me = [1, 0.541, 0, 1]
        boot_banner()
        Window.clearcolor = self.theme_bg

class TabBar(BoxLayout):
    def __init__(self, sm, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = 0.08; self.spacing = 0
        app = App.get_running_app()
        tabs = [("nearby", "📡\nNearby"), ("chats", "💬\nChats"), ("status", "⚡\nStatus"), ("profile", "👤\nProfile"), ("settings", "⚙\nSettings")]
        for name, txt in tabs:
            btn = Button(text=txt, background_normal="", background_color=app.theme_bg, color=app.theme_muted, font_size="10sp", bold=True)
            btn.bind(on_press=lambda x, n=name: self.go(sm, n))
            self.add_widget(btn)
    def go(self, sm, name):
        sm.current = name

class NearbyScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=15, spacing=10)
        app = App.get_running_app()
        
        sbar = BoxLayout(size_hint_y=0.05, spacing=10)
        sbar.add_widget(PulsingDot())
        sbar.add_widget(Label(text="MESH NODE · LOCAL", color=app.theme_muted, font_size="10sp"))
        sbar.add_widget(Label(text="", color=app.theme_muted, font_size="10sp", halign="right"))
        layout.add_widget(sbar)

        appbar = BoxLayout(size_hint_y=0.1, spacing=10)
        appbar.add_widget(Label(text="Abali kumpi\n4 peers · 1 drum", color=app.theme_text, font_size="14sp", bold=True, halign="left", valign="top"))
        appbar.add_widget(Pill(text="RADIO", bg_color=[0.24, 0.86, 0.52, 1]))
        layout.add_widget(appbar)

        scroll = ScrollView()
        content = BoxLayout(orientation="vertical", spacing=8, size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        
        for p in directory.list_peers():
            card = BoxLayout(orientation="horizontal", size_hint_y=None, height=60, spacing=10, padding=5)
            card.add_widget(Avatar(initial=p["name"][0], bg_color=p["color"]))
            info = BoxLayout(orientation="vertical")
            info.add_widget(Label(text=f"{p['name']}  {p['tag']}", color=app.theme_text, font_size="12sp", bold=True, halign="left"))
            info.add_widget(Label(text=f"{p['place']} · {p['dist']} · {p['code']}", color=app.theme_muted, font_size="10sp", halign="left"))
            card.add_widget(info)
            card.add_widget(SignalBars(strength=p["strength"]))
            content.add_widget(card)
        scroll.add_widget(content)
        layout.add_widget(scroll)
        self.add_widget(layout)

class ChatsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=15, spacing=10)
        app = App.get_running_app()
        
        sbar = BoxLayout(size_hint_y=0.05, spacing=10)
        sbar.add_widget(PulsingDot())
        sbar.add_widget(Label(text="MESH NODE · LOCAL", color=app.theme_muted, font_size="10sp"))
        layout.add_widget(sbar)

        appbar = BoxLayout(size_hint_y=0.1, spacing=10)
        appbar.add_widget(Label(text="Emboozi\n4 conversations · 1 unread", color=app.theme_text, font_size="14sp", bold=True, halign="left", valign="top"))
        appbar.add_widget(Pill(text="MESH", bg_color=[0.118, 0.565, 1, 1]))
        layout.add_widget(appbar)

        scroll = ScrollView()
        content = BoxLayout(orientation="vertical", spacing=8, size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        
        story_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=70, spacing=10, padding=[0,0,0,10])
        for s in STATUS:
            story_box = BoxLayout(orientation="vertical", size_hint_x=None, width=60)
            story_box.add_widget(StoryRing(initial=s["name"][0], bg_color=s["color"]))
            story_box.add_widget(Label(text=s["name"], color=app.theme_muted, font_size="9sp", halign="center"))
            story_row.add_widget(story_box)
        content.add_widget(story_row)

        for p in PEOPLE:
            btn = BoxLayout(orientation="horizontal", size_hint_y=None, height=60, spacing=10, padding=5)
            btn.add_widget(Avatar(initial=p["name"][0], bg_color=p["color"]))
            info = BoxLayout(orientation="vertical")
            info.add_widget(Label(text=p["name"], color=app.theme_text, font_size="12sp", bold=True, halign="left"))
            info.add_widget(Label(text="Tap to open chat...", color=app.theme_muted, font_size="10sp", halign="left"))
            btn.add_widget(info)
            btn.add_widget(Label(text="›", color=app.theme_muted, font_size="20sp"))
            
            # FIXED LAMBDA: Correctly captures (instance, touch)
            btn.bind(on_touch_down=lambda instance, touch, name=p["name"], hash=p["code"], b=btn: self.open_chat(name, hash) if b.collide_point(touch.x, touch.y) else None)
            content.add_widget(btn)
        scroll.add_widget(content)
        layout.add_widget(scroll)
        self.add_widget(layout)
    def open_chat(self, name, hash):
        self.manager.get_screen('chat_detail').load_contact(name, hash)
        self.manager.current = 'chat_detail'

class StatusScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.add_widget(BoardWidget())

class ChatDetailScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_hash = ""
        layout = BoxLayout(orientation="vertical")
        app = App.get_running_app()
        
        sbar = BoxLayout(size_hint_y=0.05, spacing=10)
        sbar.add_widget(PulsingDot())
        sbar.add_widget(Label(text="MESH NODE · LOCAL", color=app.theme_muted, font_size="10sp"))
        layout.add_widget(sbar)

        self.header = BoxLayout(size_hint_y=0.1, spacing=10)
        self.header.add_widget(Label(text="Mukasa\nMbarara · 270 km · B12D·44A7", color=app.theme_text, font_size="14sp", bold=True, halign="left", valign="top"))
        self.header.add_widget(Pill(text="FAR", bg_color=[1, 0.690, 0.125, 1]))
        layout.add_widget(self.header)
        ctrl = BoxLayout(size_hint_y=0.07, spacing=5)
        clear_btn = Button(text="Clear", background_normal="", background_color=(1,0.69,0.125,1), color=(0,0,0,1), bold=True)
        clear_btn.bind(on_press=lambda x: (chatops.clear_chat(self.current_hash), self.msg_list.clear_widgets()))
        block_btn = Button(text="Block", background_normal="", background_color=(1,0.30,0.18,1), color=(1,1,1,1), bold=True)
        block_btn.bind(on_press=lambda x: chatops.block(self.current_hash))
        ctrl.add_widget(clear_btn); ctrl.add_widget(block_btn)
        layout.add_widget(ctrl)
        
        self.msg_area = ScrollView()
        self.msg_list = BoxLayout(orientation="vertical", spacing=8, size_hint_y=None, padding=10)
        self.msg_list.bind(minimum_height=self.msg_list.setter("height"))
        self.msg_area.add_widget(self.msg_list)
        
        self.input_row = BoxLayout(size_hint_y=0.1, spacing=5, padding=5)
        self.txt_input = TextInput(hint_text="Write message...", background_color=app.theme_surface, foreground_color=app.theme_text, multiline=False, hint_text_color=app.theme_muted)
        self.send_btn = Button(text="➤", background_normal="", background_color=app.theme_primary, color=[1,1,1,1], bold=True, size_hint_x=0.15)
        self.send_btn.bind(on_press=self.send_msg)
        self.input_row.add_widget(self.txt_input); self.input_row.add_widget(self.send_btn)
        
        layout.add_widget(self.msg_area); layout.add_widget(self.input_row)
        self.add_widget(layout)

    def load_contact(self, name, hash):
        self.current_hash = hash
        self.header.clear_widgets()
        self.header.add_widget(Label(text=f"{name}\n{hash[:8]}", color=App.get_running_app().theme_text, font_size="14sp", bold=True, halign="left", valign="top"))
        self.header.add_widget(Pill(text="FAR", bg_color=[1, 0.690, 0.125, 1]))
        
        self.msg_list.clear_widgets()
        self.add_bubble("Bw'onotuuka Mbarara, mpita.", False, "Yesterday")
        self.add_bubble("Nzijja ku Sunday. [◍ carried]", True, "08:20")
        sys_note = Label(text="No radio road to Mbarara yet — bundle held at the drum", color=App.get_running_app().theme_muted, font_size="10sp", halign="center", size_hint_y=None, height=30)
        self.msg_list.add_widget(sys_note)
        self.msg_list.height = len(self.msg_list.children) * 50

    def add_bubble(self, text, is_me, time):
        app = App.get_running_app()
        bubble = MDBubble(is_me=is_me)
        bubble.add_widget(Label(text=text, color=[1,1,1,1] if is_me else app.theme_text, font_size="12sp", halign="left", valign="middle"))
        if is_me:
            bubble.add_widget(Label(text=time, color=[1,1,1,0.8], font_size="9sp", halign="right"))
        self.msg_list.add_widget(bubble)
        self.msg_list.height = len(self.msg_list.children) * 50

    def send_msg(self, instance):
        text = self.txt_input.text.strip()
        if not text or not self.current_hash: return
        if not guards.check_rate_limit(self.current_hash):
            return
        outbox.queue_message(self.current_hash, text)
        self.add_bubble(text, True, "now")
        self.txt_input.text = ""

class ProfileScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=20, spacing=15)
        app = App.get_running_app()
        layout.add_widget(Avatar(initial="N", bg_color=app.theme_primary, size=[80,80]))
        layout.add_widget(Label(text=profile.get_name(), color=app.theme_text, font_size="24sp", bold=True, halign="center"))
        layout.add_widget(Label(text=profile.get_code(), color=app.theme_muted, font_size="12sp", halign="center"))
        copy_btn = Button(text="Copy Code", size_hint_y=0.08, background_normal="", background_color=(0.118,0.565,1,1), color=(1,1,1,1), bold=True)
        copy_btn.bind(on_press=lambda x: Clipboard.copy(profile.get_code()))
        layout.add_widget(copy_btn)
        layout.add_widget(Label(text=metrics.summary(), color=(0.29,0.35,0.45,1), font_size="12sp", size_hint_y=0.08))
        
        stats = BoxLayout(spacing=10, size_hint_y=0.1)
        stats.add_widget(Label(text="4\nChats", color=app.theme_text, font_size="12sp", bold=True, halign="center"))
        stats.add_widget(Label(text="2\nStatus", color=app.theme_text, font_size="12sp", bold=True, halign="center"))
        stats.add_widget(Label(text="1\nDrum", color=app.theme_text, font_size="12sp", bold=True, halign="center"))
        layout.add_widget(stats)
        self.add_widget(layout)

class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=20, spacing=15)
        app = App.get_running_app()
        layout.add_widget(Label(text="Entegeka", color=app.theme_text, font_size="20sp", bold=True, size_hint_y=0.1))
        
        lang_box = BoxLayout(size_hint_y=0.1, spacing=10)
        lang_box.add_widget(Button(text="EN", background_color=app.theme_surface, color=app.theme_text))
        lang_box.add_widget(Button(text="LG", background_color=app.theme_primary, color=[1,1,1,1]))
        layout.add_widget(lang_box)

        switch_row = BoxLayout(size_hint_y=0.1, spacing=10)
        switch_row.add_widget(Label(text="Radio Only", color=app.theme_text, valign="middle"))
        sw = MDSwitch()
        
        # FIXED LAMBDA: Correctly captures (instance, touch)
        sw.bind(on_touch_down=lambda instance, touch, s=sw: setattr(s, 'is_on', not s.is_on) if s.collide_point(touch.x, touch.y) else None)
        switch_row.add_widget(sw)
        layout.add_widget(switch_row)

        radio_btn = Button(text="Radio Only: " + ("ON" if config.get("radio_only") else "OFF"), size_hint_y=0.07, background_normal="", background_color=(0.95,0.96,0.98,1), color=(0.1,0.1,0.1,1), bold=True)
        radio_btn.bind(on_press=lambda b: (config.set("radio_only", not config.get("radio_only")), setattr(b, "text", "Radio Only: " + ("ON" if config.get("radio_only") else "OFF"))))
        layout.add_widget(radio_btn)
        boost_btn = Button(text="Internet Boost: " + ("ON" if config.get("internet_boost") else "OFF"), size_hint_y=0.07, background_normal="", background_color=(0.95,0.96,0.98,1), color=(0.1,0.1,0.1,1), bold=True)
        boost_btn.bind(on_press=lambda b: (config.set("internet_boost", not config.get("internet_boost")), setattr(b, "text", "Internet Boost: " + ("ON" if config.get("internet_boost") else "OFF"))))
        layout.add_widget(boost_btn)
        pin_input = TextInput(hint_text="Set new PIN", password=True, multiline=False, size_hint_y=0.07)
        setpin_btn = Button(text="Set PIN", size_hint_y=0.07, background_normal="", background_color=(0.545,0.361,0.965,1), color=(1,1,1,1), bold=True)
        setpin_btn.bind(on_press=lambda x: security.set_pin(pin_input.text.strip()))
        layout.add_widget(pin_input)
        layout.add_widget(setpin_btn)
        export_btn = Button(text="Export Bundles to USB", size_hint_y=0.1, background_normal="", background_color=(0.24,0.86,0.52,1), color=(1,1,1,1), bold=True)
        export_btn.bind(on_press=lambda x: sneakernet.export_bundles(os.path.expanduser("~/zica_export.json")))
        layout.add_widget(export_btn)
        import_btn = Button(text="Import Bundles from USB", size_hint_y=0.1, background_normal="", background_color=(0.118,0.565,1,1), color=(1,1,1,1), bold=True)
        import_btn.bind(on_press=lambda x: sneakernet.import_bundles(os.path.expanduser("~/zica_export.json")))
        layout.add_widget(import_btn)
        theme_btn = Button(text="Toggle Theme (Light/Dark)", background_normal="", background_color=app.theme_primary, color=[1,1,1,1], bold=True, size_hint_y=0.1)
        theme_btn.bind(on_press=lambda x: app.toggle_theme())
        layout.add_widget(theme_btn)

        layout.add_widget(Label(text="ZICA v0.3.0 · RSSA Ltd", color=app.theme_muted, font_size="12sp", pos_hint={"center_x": 0.5}))
        self.add_widget(layout)

if __name__ == "__main__":
    ZicaNodeApp().run()
