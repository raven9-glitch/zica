"""ZICA Full Node: Blueprint v3 UI + Mesh Engine."""
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import identity, contacts, outbox, mesh_engine

C_BG = (0.024, 0.035, 0.059, 1)
C_SURF = (0.067, 0.102, 0.169, 1)
C_GOLD = (1, 0.69, 0.125, 1)
C_INK = (0.957, 0.937, 0.898, 1)
C_MUTED = (0.561, 0.635, 0.745, 1)
C_BLACK = (0, 0, 0, 1)

engine = mesh_engine.MeshEngine()

class TabBar(BoxLayout):
    def __init__(self, sm, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = 0.08; self.spacing = 0; self.padding = 0
        for name, txt in [("nearby", "Nearby"), ("chats", "Chats"), ("profile", "Profile"), ("settings", "Settings")]:
            btn = Button(text=txt, background_normal="", background_color=C_SURF, color=C_MUTED, font_size="12sp")
            btn.bind(on_press=lambda x, n=name: self.go(sm, n))
            self.add_widget(btn)
    def go(self, sm, name):
        sm.current = name
        for btn in self.children: btn.color = C_MUTED

class NearbyScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=15, spacing=10)
        layout.add_widget(Label(text="Abali kumpi", color=C_GOLD, font_size="22sp", size_hint_y=0.1, halign="left"))
        scroll = ScrollView()
        content = BoxLayout(orientation="vertical", spacing=8, size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        peers = contacts.get_contacts()
        if not peers: content.add_widget(Label(text="No peers found. Turn on hotspot.", color=C_MUTED, size_hint_y=None, height=50))
        for h, n, p in peers:
            row = BoxLayout(size_hint_y=None, height=60, spacing=10, padding=5)
            row.add_widget(Label(text=n[0], color=C_BLACK, font_size="20sp", size_hint_x=0.1))
            row.add_widget(Label(text=f"{n}\n{h[:8]} · 40m", color=C_INK, font_size="14sp", halign="left", valign="middle"))
            row.add_widget(Label(text="PAIRED", color=(0.24, 0.86, 0.52, 1), font_size="10sp", halign="right"))
            content.add_widget(row)
        scroll.add_widget(content)
        layout.add_widget(scroll)
        self.add_widget(layout)

class ChatsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=15)
        layout.add_widget(Label(text="Emboozi", color=C_GOLD, font_size="22sp", size_hint_y=0.1, halign="left"))
        layout.add_widget(Label(text="Chat history coming soon...", color=C_MUTED))
        self.add_widget(layout)

class ProfileScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=20, spacing=15)
        layout.add_widget(Label(text="Profile", color=C_GOLD, font_size="22sp", size_hint_y=0.1))
        layout.add_widget(Label(text="Nakato", color=C_INK, font_size="24sp", halign="center"))
        layout.add_widget(Label(text=f"Code: {engine.my_code[:16]}...", color=C_INK, font_size="14sp"))
        stats = BoxLayout(size_hint_y=0.1, spacing=10)
        stats.add_widget(Label(text="4 Chats", color=C_MUTED, font_size="12sp"))
        stats.add_widget(Label(text="1 Drum", color=C_MUTED, font_size="12sp"))
        layout.add_widget(stats)
        self.add_widget(layout)

class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=20, spacing=15)
        layout.add_widget(Label(text="Entegeka", color=C_GOLD, font_size="22sp", size_hint_y=0.1))
        layout.add_widget(Label(text="Radio Only: OFF", color=C_INK, font_size="16sp"))
        layout.add_widget(Label(text="Internet Boost: ON", color=C_INK, font_size="16sp"))
        layout.add_widget(Label(text="ZICA v0.3.0 · RSSA Ltd", color=C_MUTED, font_size="12sp", pos_hint={"center_x": 0.5}))
        self.add_widget(layout)

class ZicaNodeApp(App):
    def build(self):
        Window.clearcolor = C_BG
        engine.start()
        sm = ScreenManager()
        sm.add_widget(NearbyScreen(name="nearby"))
        sm.add_widget(ChatsScreen(name="chats"))
        sm.add_widget(ProfileScreen(name="profile"))
        sm.add_widget(SettingsScreen(name="settings"))
        root = BoxLayout(orientation="vertical")
        root.add_widget(sm)
        root.add_widget(TabBar(sm))
        return root

    def on_stop(self):
        engine.stop()

if __name__ == "__main__":
    ZicaNodeApp().run()
