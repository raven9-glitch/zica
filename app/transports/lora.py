"""LoRa transport: long-haul radio via RNode. V2 the dream."""

def open_serial():
    print("LORA: opening RNode over serial USB")
    print("LORA: tuning to 868 MHz, spreading factor 9")

def transmit(bundle):
    print("LORA: transmitting sealed bundle over the air")
    print("LORA: slow, bytes per second, text only")

def receive():
    print("LORA: listening for bundles from distant drums")
    print("LORA: bundle received from drum-3 at 12km")

if __name__ == "__main__":
    open_serial()
    transmit("bundle-for-Mbarara")
    receive()
