# ZICA — Zero Internet Chat App

**Offline-first mesh messaging for Uganda.**
**Developed by RSSA Ltd.**

Messages that keep moving when the internet stops. Phones talk directly over hotspot and Bluetooth. Drums (relays) hold sealed bundles for people who are not around yet. The drum cannot read the bundles. Envelopes only, never letters.

## The Problem

Uganda shut the internet in January 2021 and January 2026. When the net goes off, communication dies. WhatsApp, Telegram, Signal — all dead. ZICA keeps it alive.

## What Works Today (v0.2.0)

The core engine is proven and live. Here is the real demo transcript from December 2026:

```
DRUM: stored sealed bundle for a583a4ed (cannot read it)
DRUM: fetch request for a583a4ed
DRUM: handing over 1 bundle(s)
ARRIVE: bundle 1 opened: Oli otya? Nze Nakato. Obubaka buno bwatambudde ku RNS Transport.
```

- Real Ed25519 identity (Reticulum) — private key never leaves device
- Real SQLite outbox — queue, dedupe, TTL, receipts
- Real mesh sealing — encrypt to recipient, prove the drum cannot read
- Real Reticulum transport — store-and-forward over TCP, ready for multi-hop
- CI green — GitHub Actions runs tests on every push
- Release v0.2.0-rns — tagged and published

## How It Works

1. **Phone-as-server:** Each phone runs its own hotspot. Other phones join. No SIM, no airtime, no internet.
2. **Drums (relays):** Laptops, old PCs, or Raspberry Pis at busy places (taxi parks, markets). They hold sealed bundles while the recipient is away.
3. **Sealed bundles:** Messages are encrypted to the recipient public key. The drum sees only unreadable bytes. Only the recipient can decrypt.
4. **Store-and-forward:** If the recipient is not near, the bundle waits at the drum. When they arrive, it is handed over.

## Tech Stack

- **Python 3.11+** — app, drum, dashboard, tests
- **Reticulum (RNS)** — crypto and routing engine
- **SQLite** — local storage (contacts, outbox, drum bundles)
- **Kivy** — Android UI (in progress)
- **GitHub Actions** — CI/CD, APK builds (planned)

## Security

- **Kerckhoffs principle:** Security survives the attacker reading everything except the keys.
- **No invented crypto:** We use Reticulum audited Ed25519 + X25519.
- **Trust boundaries:** Keys live only at endpoints. Relays are trusted for availability, not privacy. Every transport is untrusted.
- **Core rule:** Relays handle envelopes only. They never decrypt the payload.

## Roadmap

- [ ] **Kivy UI** — Nearby, Chats, Profile, Settings (blueprint v3 locked)
- [ ] **Media sharing** — photos, voice notes (encrypted, chunked)
- [ ] **Announce/discovery** — phone finds drum automatically, no copying keys
- [ ] **Android APK** — Buildozer CI to signed release on every tag
- [ ] **F-Droid** — open-source distribution, no Play Store dependency
- [ ] **LoRa transport** — long-haul radio via RNode (2-30km per hop)

## Install (Developers)

```fish
python3 -m venv zica-venv
source zica-venv/bin/activate.fish
pip install -r requirements.txt
python wire.py
```

## License

GPLv3 — see LICENSE file.

## Contact

RSSA Ltd · jovanraven9@gmail.com · github.com/raven9-glitch/zica
