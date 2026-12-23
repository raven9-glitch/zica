# ZICA Threat Model

## Who we defend against

- Metadata surveillance: who talks to whom.
- Content surveillance: reading the message.
- Spam and flood attacks.
- Device loss or theft.
- Government internet shutdown.

## What we do NOT defend against (be honest)

- A stolen, unlocked phone.
- Malware on the device.
- Physical coercion of the user.

## Trust boundaries

- Keys live only at the endpoints.
- Relays are trusted for availability, not privacy.
- Every transport is untrusted.

## Core rule

- Relays handle envelopes only. They never decrypt the payload.
