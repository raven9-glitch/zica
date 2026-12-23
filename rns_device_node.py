"""Device node: connects to the laptop drum over TCP, sends then fetches."""
import os, sys, RNS, time, base64
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import identity, mesh

ZICA_DIR = os.path.expanduser("~/.zica")
MY_ID = os.path.join(ZICA_DIR, "device_identity")
DRUM_ID = os.path.join(ZICA_DIR, "identity")
MESSAGE = "Oli otya? This bundle crossed from a second device over TCP."

def get_identity(path):
    if os.path.exists(path):
        return RNS.Identity.from_file(path)
    i = RNS.Identity(); i.to_file(path); return i

def connect(drum_identity):
    dd = RNS.Destination(drum_identity, RNS.Destination.OUT, RNS.Destination.SINGLE, "zica", "drum")
    RNS.Transport.request_path(dd.hash)
    time.sleep(2)
    link = RNS.Link(dd)
    timeout = 15
    while link.status != RNS.Link.ACTIVE:
        time.sleep(0.1); timeout -= 0.1
        if timeout <= 0:
            print("NODE: link timed out, is the drum IP correct?"); return None
    return link, dd

def main():
    RNS.Reticulum()
    me = get_identity(MY_ID)
    my_code = RNS.hexrep(me.hash, delimit=False)
    print("NODE: my code =", my_code[:8])

    # For the cross-device test, the drum public key must be known here.
    # On the laptop: cat ~/.zica/identity > shared to the phone, OR run both on one machine for now.
    if not os.path.exists(DRUM_ID):
        print("NODE: drum identity file not found locally. Copy ~/.zica/identity from the laptop, or test on one machine first.")
        return
    drum_identity = RNS.Identity.from_file(DRUM_ID)

    res = connect(drum_identity)
    if not res: return
    link, dd = res
    print("NODE: linked to drum")

    sealed = mesh.seal_bundle(me, MESSAGE)
    sb = base64.b64encode(sealed).decode("utf-8")
    RNS.Packet(link, ("STORE\n" + my_code + "\n" + sb).encode("utf-8")).send()
    print("NODE: shipped sealed bundle to drum")
    time.sleep(1)

    got = []
    def on_resp(data, pkt): got.append(data)
    link.set_packet_callback(on_resp)
    RNS.Packet(link, ("FETCH\n" + my_code).encode("utf-8")).send()
    for _ in range(50):
        if got: break
        time.sleep(0.1)
    if got:
        lines = got[0].decode("utf-8").strip().split("\n")
        n = int(lines[1])
        print("NODE: drum returned", n, "bundle(s)")
        cur = ""
        for ln in lines[2:]:
            if ln == "---END---":
                op = mesh.open_bundle(me, base64.b64decode(cur.strip()))
                print("NODE: OPENED:", op); cur = ""
            else:
                cur += ln + "\n"
    RNS.exit_handler()

if __name__ == "__main__":
    main()
