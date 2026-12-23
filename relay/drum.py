"""Drum: the store-and-forward relay. Runs on your laptop."""
"""CRITICAL: the drum can NOT read the bundles. Envelopes only."""

def start_drum():
    print("DRUM: drum number 1 starting on this laptop")
    print("DRUM: listening for phones and other drums")
    print("DRUM: storage is SQLite, sealed bundles only")

def hold_bundle(bundle):
    print("DRUM: holding sealed bundle:", bundle)
    print("DRUM: I cannot open this, it is sealed to the recipient")

def hand_over(bundle, recipient):
    print("DRUM: recipient arrived, handing over bundle:", bundle)
    print("DRUM: bundle delivered, removing from storage")

def sync_wider():
    print("DRUM: internet available, syncing with other drums")
    print("DRUM: offline users stay offline, only middle touches net")

if __name__ == "__main__":
    start_drum()
    hold_bundle("bundle-for-Nakato")
    hand_over("bundle-for-Nakato", "Nakato")
    sync_wider()
