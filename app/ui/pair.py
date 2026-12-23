"""Pair screen: add a new contact via QR or code."""

def show_pair_screen():
    print("PAIR: your code: 7F3A·9C21·D4E8")
    print("PAIR: show this to the person you want to add")
    print("PAIR: or scan their QR code")

def scan_code():
    print("PAIR: scanning QR...")
    print("PAIR: found code B12D·44A7·0F93")
    print("PAIR: saving contact")

if __name__ == "__main__":
    show_pair_screen()
    scan_code()
