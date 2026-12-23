# ZICA Wire Protocol (v0)

This is the contract between any two ZICA nodes. Both Kivy and Flutter clients must speak this.

## Identity

- Each node generates an Ed25519 keypair on device.
- The public key hash is the node address (the code others use).
- The private key never leaves the device.

## Addressing

- A destination is a 16-byte hash of the public key.
- Displayed as 4 groups of 4 hex chars, e.g. 7F3A 9C21 D4E8 B12D.

## Message bundle

A sealed bundle contains:
- recipient hash (16 bytes)
- sender hash (16 bytes)
- payload (encrypted to the recipient key)
- message id (8 bytes, for dedupe)
- ttl (seconds, default 86400)

## Delivery

- At-least-once. The receiver dedupes by message id.
- Receipts travel back so the sender tick becomes delivered.
- Store-and-forward: a drum holds a bundle until the recipient appears.

## Rules

- Relays handle envelopes only. They never decrypt the payload.
- One shared wire format so Kivy and Flutter interoperate.
