"""Real Reticulum Sender: Finds the drum, establishes a link, sends the sealed bundle."""
import os
import sys
import RNS
import time
import base64

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import identity
import mesh

ZICA_DIR = os.path.expanduser("~/.zica")
SENDER_ID = os.path.join(ZICA_DIR, "sender_identity")
RECIPIENT_ID = os.path.join(ZICA_DIR, "recipient_identity")
DRUM_ID = os.path.join(ZICA_DIR, "identity")
MESSAGE = "Oli otya? Nze Nakato. Obubaka buno bwatambudde ku RNS Transport."


def main():
    print("Initializing Reticulum...")
    reticulum = RNS.Reticulum()
    print("Reticulum ready.")

    if not os.path.exists(SENDER_ID):
        sender = RNS.Identity()
        sender.to_file(SENDER_ID)
        print("SEND: created sender identity")
    else:
        sender = RNS.Identity.from_file(SENDER_ID)
        print("SEND: loaded sender identity")

    if not os.path.exists(RECIPIENT_ID):
        print("SEND: ERROR - recipient identity not found. Run setup.py first.")
        return
    recipient = RNS.Identity.from_file(RECIPIENT_ID)
    recipient_code = RNS.hexrep(recipient.hash, delimit=False)
    print("SEND: sealing to recipient", recipient_code[:8])

    sealed = mesh.seal_bundle(recipient, MESSAGE)
    sealed_b64 = base64.b64encode(sealed).decode("utf-8")
    print("SEND: sealed bundle,", len(sealed), "bytes")

    if not os.path.exists(DRUM_ID):
        print("SEND: ERROR - drum identity not found locally.")
        return
    drum_identity = RNS.Identity.from_file(DRUM_ID)
    drum_dest = RNS.Destination(drum_identity, RNS.Destination.OUT, RNS.Destination.SINGLE, "zica", "drum")

    print("SEND: requesting path to drum...")
    RNS.Transport.request_path(drum_dest.hash)
    time.sleep(2)

    print("SEND: establishing secure link...")
    link = RNS.Link(drum_dest)
    timeout = 10
    while not link.status == RNS.Link.ACTIVE:
        time.sleep(0.1)
        timeout -= 0.1
        if timeout <= 0:
            print("SEND: ERROR - link establishment timed out.")
            reticulum.exit_handler()
            return

    print("SEND: link established!")
    print("SEND: transmitting sealed bundle...")
    
    payload = f"STORE\n{recipient_code}\n{sealed_b64}".encode("utf-8")
    packet = RNS.Packet(link, payload)
    receipt = packet.send()

    if receipt:
        print("SEND: drum acknowledged receipt!")
    else:
        print("SEND: failed to get receipt")

    reticulum.exit_handler()


if __name__ == "__main__":
    main()
