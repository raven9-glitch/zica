import security
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
class PinScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = BoxLayout(orientation="vertical", padding=40, spacing=15)
        lay.add_widget(Label(text="Enter PIN", font_size="24sp", bold=True, color=(1,0.541,0,1)))
        self.inp = TextInput(password=True, multiline=False, hint_text="PIN", font_size="20sp")
        lay.add_widget(self.inp)
        self.msg = Label(text="", color=(1,0.3,0.18,1))
        lay.add_widget(self.msg)
        btn = Button(text="Unlock", background_normal="", background_color=(1,0.541,0,1), color=(1,1,1,1), bold=True)
        btn.bind(on_press=self.unlock)
        lay.add_widget(btn)
        self.add_widget(lay)
    def unlock(self, *a):
        if security.verify(self.inp.text.strip()):
            self.manager.current = "nearby"
        else:
            self.msg.text = "Wrong PIN"
            self.inp.text = ""
