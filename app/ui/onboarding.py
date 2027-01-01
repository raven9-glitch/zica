"""Onboarding: 3-slide first-launch wizard."""
import os
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label

ONBOARDING_DONE = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica", "onboarding_done")

SLIDES = [
    ("Your Secret Code", "This is your identity.\nWrite it down on paper.\nIf you lose it, you lose your account."), 
    ("Pair with Friends", "Meet a friend in person.\nShare your codes.\nTap Pair to connect."), 
    ("Offline Messaging", "Messages travel offline\nthrough local Drums.\nNo internet required."), 
]

def should_show_onboarding():
    return not os.path.exists(ONBOARDING_DONE)

def mark_done():
    os.makedirs(os.path.dirname(ONBOARDING_DONE), exist_ok=True)
    with open(ONBOARDING_DONE, "w") as f:
        f.write("done")

class OnboardingScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.slide = 0
        self.layout = BoxLayout(orientation="vertical", padding=40, spacing=20)
        self.title = Label(text="", font_size="28sp", bold=True, color=(1, 0.541, 0, 1))
        self.body = Label(text="", font_size="16sp", color=(0.3, 0.3, 0.3, 1), halign="center")
        self.btn = Button(text="Next", size_hint_y=0.15, background_normal="", background_color=(1, 0.541, 0, 1), color=(1, 1, 1, 1), bold=True)
        self.btn.bind(on_press=self.next_slide)
        self.layout.add_widget(self.title)
        self.layout.add_widget(self.body)
        self.layout.add_widget(self.btn)
        self.add_widget(self.layout)
        self.render()

    def render(self):
        t, b = SLIDES[self.slide]
        self.title.text = t
        self.body.text = b
        if self.slide == len(SLIDES) - 1:
            self.btn.text = "Start Using ZICA"
            self.btn.background_color = (0.24, 0.86, 0.52, 1)
        else:
            self.btn.text = "Next"

    def next_slide(self, instance):
        if self.slide < len(SLIDES) - 1:
            self.slide += 1
            self.render()
        else:
            mark_done()
            if self.manager and self.manager.has_screen("nearby"):
                self.manager.current = "nearby"
