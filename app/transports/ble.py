"""BLE transport: Bluetooth Low Energy. V1 the hard part."""

def start_advertising():
    print("BLE: advertising I-am-here to nearby devices")
    print("BLE: scanning for other ZICA devices")

def discover_peers():
    print("BLE: found peer within 20m")
    print("BLE: signal strong enough to transfer")

def handoff(bundle, peer):
    print("BLE: handing sealed bundle to peer")
    print("BLE: transfer complete, bundle off this phone")

if __name__ == "__main__":
    start_advertising()
    discover_peers()
    handoff("bundle-for-Mukasa", "peer-Aisha")
