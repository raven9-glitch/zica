"""Setup: create the recipient identity file BEFORE the sender runs."""
import os
import RNS

ZICA_DIR = os.path.expanduser("~/.zica")
RECIPIENT_ID = os.path.join(ZICA_DIR, "recipient_identity")


def main():
    os.makedirs(ZICA_DIR, exist_ok=True)
    if os.path.exists(RECIPIENT_ID):
        print("SETUP: recipient identity already exists, skipping")
        recipient = RNS.Identity.from_file(RECIPIENT_ID)
    else:
        recipient = RNS.Identity()
        recipient.to_file(RECIPIENT_ID)
        print("SETUP: created recipient identity")

    print("SETUP: recipient code =", RNS.hexrep(recipient.hash, delimit=False))
    print("SETUP: sender can now seal bundles to this code")
    print("SETUP: when the recipient arrives, they load this file and decrypt")


if __name__ == "__main__":
    main()
