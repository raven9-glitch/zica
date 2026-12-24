"""ZICA Kivy App: Bulletproof colors + Real SQLite history."""
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "core"))
import identity, contacts, outbox

# Safe 4-number tuples for Kivy (r, g, b, alpha)
C_GOLD = (1, 0.69, 0.12, 1)
C_INK = (0.95, 0.93, 0.96, 1)
C_MUTED = (0.56, 0.63, 0.74, 1)
C_BG = (0.02, 0.03, 0.06, 1)
C_SURF = (0.07, 0.10, 0.17, 1)
C_BLACK = (0, 0, 0, 1)


class TabBar(BoxLayout):
    def __init__(self, sm, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = 0.1; self.spacing = 0
        for name, txt in [("nearby", "Nearby"), ("chats", "Chats"), ("profile", "Profile"), ("settings", "Settings")]:
            btn = Button(text=txt, background_normal="", background_color=C_BLACK, color=C_MUTED, font_size="14sp")
            btn.bind(on_press=lambda x, n=name: self.go(sm, n))
            self.add_widget(btn)
    def go(self, sm, name):
        sm.current = name
        for btn in self.children: btn.color = C_MUTED


class NearbyScreen(Screen):
    def __init__(self, sm, chat_screen, **kwargs):
        super().__init__(**kwargs)
        self.sm = sm; self.chat_screen = chat_screen
        layout = BoxLayout(orientation="vertical", padding=10, spacing=10)
        layout.add_widget(Label(text="Abali kumpi (Nearby)", color=C_GOLD, font_size="20sp", size_hint_y=0.1))
        scroll = ScrollView()
        content = BoxLayout(orientation="vertical", spacing=5, size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        peers = contacts.get_contacts()
        if not peers: content.add_widget(Label(text="No peers. Pair with someone.", color=C_MUTED, size_hint_y=None, height=40))
        for h, n, p in peers:
            btn = Button(text=f"{n} ({h[:8]})", size_hint_y=None, height=44, background_normal="", background_color=C_SURF, color=C_INK)
            btn.bind(on_press=lambda x, name=n, hash=h: self.open_chat(name, hash))
            content.add_widget(btn)
        scroll.add_widget(content); layout.add_widget(scroll)
        self.add_widget(layout)
    def open_chat(self, name, hash):
        self.chat_screen.load_contact(name, hash)
        self.sm.current = "chat_detail"


class ChatsScreen(Screen):
    def __init__(self, sm, chat_screen, **kwargs):
        super().__init__(**kwargs)
        self.sm = sm; self.chat_screen = chat_screen
        layout = BoxLayout(orientation="vertical", padding=10, spacing=10)
        layout.add_widget(Label(text="Emboozi (Chats)", color=C_GOLD, font_size="20sp", size_hint_y=0.1))
        scroll = ScrollView()
        content = BoxLayout(orientation="vertical", spacing=5, size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        peers = contacts.get_contacts()
        for h, n, p in peers:
            btn = Button(text=f"Chat with {n}", size_hint_y=None, height=44, background_normal="", background_color=C_SURF, color=C_INK)
            btn.bind(on_press=lambda x, name=n, hash=h: self.open_chat(name, hash))
            content.add_widget(btn)
        scroll.add_widget(content); layout.add_widget(scroll)
        self.add_widget(layout)
    def open_chat(self, name, hash):
        self.chat_screen.load_contact(name, hash)
        self.sm.current = "chat_detail"


class ChatDetailScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_hash = ""
        self.layout = BoxLayout(orientation="vertical")
        self.header = Label(text="Chat", color=C_GOLD, font_size="18sp", size_hint_y=0.1)
        self.msg_area = ScrollView()
        self.msg_list = BoxLayout(orientation="vertical", spacing=5, size_hint_y=None, padding=10)
        self.msg_list.bind(minimum_height=self.msg_list.setter("height"))
        self.msg_area.add_widget(self.msg_list)
        self.input_row = BoxLayout(size_hint_y=0.1, spacing=5, padding=5)
        self.txt_input = TextInput(hint_text="Write message...", background_color=C_SURF, foreground_color=C_INK, multiline=False)
        self.send_btn = Button(text="Send", background_normal="", background_color=C_GOLD, color=C_BLACK)
        self.send_btn.bind(on_press=self.send_msg)
        self.input_row.add_widget(self.txt_input); self.input_row.add_widget(self.send_btn)
        self.layout.add_widget(self.header); self.layout.add_widget(self.msg_area); self.layout.add_widget(self.input_row)
        self.add_widget(self.layout)

    def load_contact(self, name, hash):
        self.current_hash = hash
        self.header.text = f"Chat with {name} ({hash[:8]})"
        self.msg_list.clear_widgets()
        # Load real history from SQLite
        history = outbox.get_history(hash)
        if not history:
            self.add_bubble(f"Started chat with {name}", False)
        else:
            for text, status in history:
                self.add_bubble(f"{text} [{status}]", True)

    def add_bubble(self, text, is_me):
        # Safe tuple colors only
        txt_color = C_BLACK if is_me else C_INK
        lbl = Label(text=text, color=txt_color, size_hint_y=None, height=40, halign="left", valign="middle")
        lbl.bind(size=lbl.setter("text_size"))
        row = BoxLayout(size_hint_y=None, height=40)
        row.add_widget(lbl)
        self.msg_list.add_widget(row)
        self.msg_list.height = len(self.msg_list.children) * 45

    def send_msg(self, instance):
        text = self.txt_input.text.strip()
        if not text or not self.current_hash: return
        msg_id = outbox.queue_message(self.current_hash, text)
        self.add_bubble(f"{text} [sent]", True)
        self.txt_input.text = ""


class ProfileScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=20)
        layout.add_widget(Label(text="Profile", color=C_GOLD, font_size="20sp", size_hint_y=0.1))
        code = identity.get_code(identity.load_identity())
        layout.add_widget(Label(text=f"Code: {code[:16]}...", color=C_INK, font_size="14sp"))
        self.add_widget(layout)


class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=20)
        layout.add_widget(Label(text="Entegeka (Settings)", color=C_GOLD, font_size="20sp", size_hint_y=0.1))
        layout.add_widget(Label(text="Language: Luganda / English", color=C_INK))
        self.add_widget(layout)


class ZICAApp(App):
    def build(self):
        Window.clearcolor = C_BG
        sm = ScreenManager()
        chat_detail = ChatDetailScreen(name="chat_detail")
        nearby = NearbyScreen(sm, chat_detail, name="nearby")
        chats = ChatsScreen(sm, chat_detail, name="chats")
        sm.add_widget(nearby); sm.add_widget(chats); sm.add_widget(chat_detail)
        sm.add_widget(ProfileScreen(name="profile"))
        sm.add_widget(SettingsScreen(name="settings"))
        root = BoxLayout(orientation="vertical")
        root.add_widget(sm)
        root.add_widget(TabBar(sm))
        return root

if __name__ == "__main__": ZICAApp().run()
