"""Identity: real Ed25519 keypair via Reticulum. No server, no account."""
import os
import RNS

ZICA_DIR = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica")
IDENTITY_FILE = os.path.join(ZICA_DIR, "identity")


def ensure_dir():
    os.makedirs(ZICA_DIR, exist_ok=True)


def create_identity():
    ensure_dir()
    identity = RNS.Identity()
    identity.to_file(IDENTITY_FILE)
    print("IDENTITY: new Ed25519 keypair generated")
    print("IDENTITY: private key saved to", IDENTITY_FILE)
    return identity


def load_identity():
    if os.path.exists(IDENTITY_FILE):
        identity = RNS.Identity.from_file(IDENTITY_FILE)
        print("IDENTITY: loaded existing keypair from disk")
        return identity
    return create_identity()


def get_code(identity):
    return RNS.hexrep(identity.hash, delimit=False)


if __name__ == "__main__":
    identity = load_identity()
    print("IDENTITY: your public code is", get_code(identity))
    print("IDENTITY: run me again - the code must stay the SAME")
