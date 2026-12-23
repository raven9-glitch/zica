"""Wire: the full ZICA flow. Identity -> contacts -> guards -> outbox -> mesh."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))

import RNS
import identity
import contacts
import guards
import outbox
import mesh


def main():
    print("=" * 56)
    print("ZICA WIRE - full flow on one machine")
    print("=" * 56)

    me = identity.load_identity()
    my_code = identity.get_code(me)
    print("[1] MY CODE:", my_code)

    friend = RNS.Identity()
    friend_code = RNS.hexrep(friend.hash, delimit=False)
    print("[2] FRIEND CODE:", friend_code)

    contacts.add_contact("Mukasa", friend_code)
    print("[3] PAIRED with Mukasa")

    allowed = guards.check_sender(friend_code)
    print("[4] GUARD:", "allowed" if allowed else "blocked")

    msg_id = outbox.queue_message(friend_code, "Oli otya? Emmere etuuse.")
    print("[5] OUTBOX: queued", msg_id)

    sealed = mesh.seal_bundle(friend, "Oli otya? Emmere etuuse.")
    print("[6] MESH: sealed bundle", sealed[:16], "...")

    opened = mesh.open_bundle(friend, sealed)
    print("[7] FRIEND READS:", opened)

    outbox.mark_delivered(msg_id)
    print("[8] OUTBOX: delivered")

    print("=" * 56)
    print("ZICA WIRE - flow complete")
    print("=" * 56)


if __name__ == "__main__":
    main()
