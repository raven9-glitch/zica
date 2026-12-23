"""ZICA Kivy UI: minimal app showing identity and send screen."""
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import identity
import mesh
import RNS


class ZICAApp(App):
    def build(self):
        Window.size = (360, 640)

        self.me = identity.load_identity()
        self.my_code = identity.get_code(self.me)

        layout = BoxLayout(orientation="vertical", padding=20, spacing=10)

        header = Label(
            text="[b]ZICA[/b] - Zero Internet Chat App",
            markup=True,
            font_size="24sp",
            color=(1, 0.69, 0.12, 1),
            size_hint_y=0.1
        )
        layout.add_widget(header)

        code_label = Label(
            text="My code: " + self.my_code[:16] + "...",
            font_size="14sp",
            color=(0.8, 0.8, 0.8, 1),
            size_hint_y=0.05
        )
        layout.add_widget(code_label)

        layout.add_widget(Label(text="Send message:", font_size="16sp", color=(0.9, 0.9, 0.9, 1)))

        self.msg_input = TextInput(
            hint_text="Type your message in Luganda or English...",
            multiline=False,
            font_size="16sp",
            size_hint_y=0.1
        )
        layout.add_widget(self.msg_input)

        send_btn = Button(
            text="Send",
            font_size="18sp",
            background_color=(0.24, 0.86, 0.52, 1),
            size_hint_y=0.1
        )
        send_btn.bind(on_press=self.send_message)
        layout.add_widget(send_btn)

        self.status = Label(
            text="Ready",
            font_size="14sp",
            color=(0.6, 0.6, 0.6, 1),
            size_hint_y=0.5
        )
        layout.add_widget(self.status)

        return layout

    def send_message(self, instance):
        msg = self.msg_input.text.strip()
        if not msg:
            self.status.text = "Type a message first"
            return

        self.status.text = "Sealing message..."
        sealed = mesh.seal_bundle(self.me, msg)
        self.status.text = f"Sealed {len(sealed)} bytes\nMessage: {msg}\n\n(In production, this would ship to a drum)"
        self.msg_input.text = ""


if __name__ == "__main__":
    ZICAApp().run()
