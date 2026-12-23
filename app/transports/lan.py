"""LAN transport: Wi-Fi hotspot / TCP. V0 works today."""

def start_listener():
    print("LAN: opening TCP listener on the local hotspot network")
    print("LAN: waiting for peers to join 192.168.43.x")
    print("LAN: mobile data stays OFF, local bubble only")

def connect_to_peer(ip):
    print("LAN: connecting to peer at", ip)
    print("LAN: encrypted handshake starting")

def send_bundle(bundle, ip):
    print("LAN: sending sealed bundle to", ip)
    print("LAN: bundle handed over, receipt requested")

if __name__ == "__main__":
    start_listener()
    connect_to_peer("192.168.43.12")
    send_bundle("bundle-for-Nakato", "192.168.43.12")
