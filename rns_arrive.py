"""Real Reticulum Arrive: Connects to drum, fetches sealed bundles, decrypts them."""
import os
import sys
import RNS
import time
import base64

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import identity
import mesh

ZICA_DIR = os.path.expanduser("~/.zica")
RECIPIENT_ID = os.path.join(ZICA_DIR, "recipient_identity")
DRUM_ID = os.path.join(ZICA_DIR, "identity")


def main():
    print("Initializing Reticulum...")
    reticulum = RNS.Reticulum()
    print("Reticulum ready.")

    if not os.path.exists(RECIPIENT_ID):
        print("ARRIVE: ERROR - recipient identity not found. Run setup.py first.")
        return
    recipient = RNS.Identity.from_file(RECIPIENT_ID)
    my_code = RNS.hexrep(recipient.hash, delimit=False)
    print("ARRIVE: my code =", my_code[:8])

    if not os.path.exists(DRUM_ID):
        print("ARRIVE: ERROR - drum identity not found locally.")
        return
    drum_identity = RNS.Identity.from_file(DRUM_ID)
    drum_dest = RNS.Destination(drum_identity, RNS.Destination.OUT, RNS.Destination.SINGLE, "zica", "drum")

    print("ARRIVE: requesting path to drum...")
    RNS.Transport.request_path(drum_dest.hash)
    time.sleep(2)

    print("ARRIVE: establishing secure link...")
    link = RNS.Link(drum_dest)
    timeout = 10
    while not link.status == RNS.Link.ACTIVE:
        time.sleep(0.1)
        timeout -= 0.1
        if timeout <= 0:
            print("ARRIVE: ERROR - link establishment timed out.")
            reticulum.exit_handler()
            return

    print("ARRIVE: link established!")
    print("ARRIVE: requesting bundles...")
    
    response_data = []
    def handle_response(data, pkt):
        response_data.append(data)
    link.set_packet_callback(handle_response)
    
    payload = f"FETCH\n{my_code}".encode("utf-8")
    RNS.Packet(link, payload).send()
    
    for _ in range(50):
        if response_data:
            break
        time.sleep(0.1)
        
    if not response_data:
        print("ARRIVE: no response from drum")
        reticulum.exit_handler()
        return
        
    text = response_data[0].decode("utf-8")
    lines = text.strip().split("\n")
    if lines[0] != "OK":
        print("ARRIVE: unexpected response:", lines[0])
        reticulum.exit_handler()
        return
        
    count = int(lines[1])
    print("ARRIVE: drum handed over", count, "sealed bundle(s)")
    
    if count == 0:
        print("ARRIVE: nothing waiting for me")
    else:
        bundles = []
        current = ""
        for line in lines[2:]:
            if line == "---END---":
                if current:
                    bundles.append(current)
                    current = ""
            else:
                current += line + "\n"
                
        for i, sealed_b64 in enumerate(bundles, 1):
            sealed = base64.b64decode(sealed_b64.strip())
            opened = mesh.open_bundle(recipient, sealed)
            print(f"ARRIVE: bundle {i} opened: {opened}")

    reticulum.exit_handler()


if __name__ == "__main__":
    main()
