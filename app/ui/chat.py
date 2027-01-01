from core import outbox, mesh_engine
"""Chat screen: conversation with one person."""

def open_chat(name):
    print("CHAT: opening conversation with", name)
    print("CHAT: showing message history")
    print("  - them: Oli otya? Emmere etuuse.")
    print("  - me: Ndi bulungi. ✓✓ delivered")
    print("CHAT: type message below")

def send_message(text):
    print("CHAT: sending:", text)
    print("CHAT: status = sent ✓")
    print("CHAT: waiting for receipt")

if __name__ == "__main__":
    open_chat("Nakato")
    send_message("Njija ku ssaawa mukaaga")
