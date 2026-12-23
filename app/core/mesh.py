"""Mesh: real bundle sealing. Encrypt to recipient, prove the drum cannot read."""
import RNS


def seal_bundle(recipient_identity, message_text):
    plaintext = message_text.encode("utf-8")
    sealed = recipient_identity.encrypt(plaintext)
    return sealed


def open_bundle(recipient_identity, sealed):
    plaintext = recipient_identity.decrypt(sealed)
    return plaintext.decode("utf-8")


if __name__ == "__main__":
    print("MESH: simulating two phones on one machine")

    nakato = RNS.Identity()
    print("MESH: Nakato code =", RNS.hexrep(nakato.hash, delimit=False))

    mukasa = RNS.Identity()
    print("MESH: Mukasa code =", RNS.hexrep(mukasa.hash, delimit=False))

    message = "Oli otya? Emmere etuuse ku katale."
    print("MESH: Nakato wants to send:", message)

    sealed = seal_bundle(mukasa, message)
    print("MESH: sealed bundle the drum carries:", sealed[:24], "...")
    print("MESH: the drum sees only those bytes. It cannot read them.")

    opened = open_bundle(mukasa, sealed)
    print("MESH: Mukasa opened it:", opened)

    result = nakato.decrypt(sealed)
    if result is None:
        print("MESH: CONFIRMED - Nakato cannot read it. Decrypt returned None.")
    elif result == message.encode("utf-8"):
        print("MESH: ERROR - Nakato read the message. Crypto is broken.")
    else:
        print("MESH: CONFIRMED - Nakato gets unreadable garbage, not the message.")
