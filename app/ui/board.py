import os, json, time
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
BOARD = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica", "board.json")
def _load():
    if os.path.exists(BOARD):
        return json.load(open(BOARD))
    return []
def _save(p):
    json.dump(p, open(BOARD, "w"))
def _txt():
    a = App.get_running_app()
    return getattr(a, "theme_text", (0, 0, 0, 1))
class BoardWidget(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", padding=15, spacing=10, **kw)
        self.add_widget(Label(text="Local Board", font_size="20sp", bold=True, color=(1,0.541,0,1), size_hint_y=0.1))
        self.scroll = ScrollView()
        self.list = BoxLayout(orientation="vertical", size_hint_y=None, spacing=8)
        self.list.bind(minimum_height=self.list.setter("height"))
        self.scroll.add_widget(self.list)
        self.add_widget(self.scroll)
        row = BoxLayout(size_hint_y=0.12, spacing=5)
        self.inp = TextInput(hint_text="Post a status...", multiline=False)
        btn = Button(text="Post", size_hint_x=0.25, background_normal="", background_color=(1,0.541,0,1), color=(1,1,1,1))
        btn.bind(on_press=self.post)
        row.add_widget(self.inp); row.add_widget(btn)
        self.add_widget(row)
        self.refresh()
    def refresh(self):
        self.list.clear_widgets()
        tc = _txt()
        for p in _load():
            self.list.add_widget(Label(text=p["name"] + ": " + p["text"], size_hint_y=None, height=40, color=tc, halign="left"))
    def post(self, *a):
        t = self.inp.text.strip()
        if not t:
            return
        import profile
        posts = _load()
        posts.append({"name": profile.get_name(), "text": t, "time": time.time()})
        _save(posts)
        self.inp.text = ""
        self.refresh()
