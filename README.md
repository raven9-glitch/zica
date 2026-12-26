╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   ██████╗ ███████╗███████╗███████╗ █████╗                    ║
║   ██╔══██╗██╔════╝██╔════╝██╔════╝██╔══██╗                   ║
║   ██████╔╝███████╗███████╗███████╗███████║                   ║
║   ██╔══██╗╚════██║╚════██║╚════██║██╔══██║                   ║
║   ██║  ██║███████║███████║███████║██║  ██║                   ║
║   ╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝╚═╝  ╚═╝                   ║
║                                                              ║
║   ZICA — Zero Internet Chat App                              ║
║   Offline-first mesh messaging                               ║
║   RSSA Ltd · github.com/raven9-glitch/zica                   ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

# ZICA — Zero Internet Chat App

**Offline-first mesh messaging for communities, organizations, and enterprises.**
**Developed by RSSA Ltd.**

Messages that keep moving when the internet stops. Phones talk directly over hotspot and Bluetooth. Drums (relays) hold sealed bundles for people who are not around yet. The drum cannot read the bundles. Envelopes only, never letters.

## The Problem

Internet shutdowns, blackouts, cable cuts, rural dead zones, disaster response, field operations — communication dies when infrastructure fails. WhatsApp, Telegram, Signal all rely on centralized servers. When those servers are unreachable, communities, organizations, and teams are cut off.

This is not a Uganda problem. It is a **universal infrastructure problem**.

## The Solution

ZICA is a peer-to-peer mesh messaging app. It allows devices to communicate directly over local Wi-Fi and Bluetooth, without needing the internet. If a recipient is out of range, messages are securely stored at local Drums (relay nodes) and forwarded when the recipient comes back online.

**Who uses it:**
- **Communities** — neighborhoods, villages, campuses, markets
- **Organizations** — NGOs, clinics, schools, churches, cooperatives
- **Enterprises** — field teams, remote sites, disaster recovery
- **Anyone** who needs communication that survives when the switch flips

## How It Works

1. **Phone-as-server:** Each device runs its own hotspot or radio. Others join. No SIM, no airtime, no internet.
2. **Drums (relays):** Laptops, old PCs, Raspberry Pis, or LoRa boards at busy places. They hold sealed bundles while the recipient is away.
3. **Sealed bundles:** Messages are encrypted to the recipient public key. The drum sees only unreadable bytes. Only the recipient can decrypt.
4. **Store-and-forward:** If the recipient is not near, the bundle waits at the drum. When they arrive, it is handed over.

## What Works Today (v0.2.0)

The core engine is proven. Real demo transcript:

DRUM: stored sealed bundle for a583a4ed (cannot read it)
DRUM: fetch request for a583a4ed
DRUM: handing over 1 bundle(s)
ARRIVE: bundle 1 opened: Oli otya? Nze Nakato. Obubaka buno bwatambudde ku RNS Transport.

- **Real Ed25519 identity** (Reticulum) — private key never leaves device
- **Real SQLite outbox** — queue, dedupe, TTL, receipts
- **Real mesh sealing** — encrypt to recipient, prove the drum cannot read
- **Real Reticulum transport** — store-and-forward over TCP, ready for multi-hop
- **Release v0.2.0-rns** — tagged and published

## Tech Stack

- **Python 3.11+** — app, drum, dashboard, tests
- **Reticulum (RNS)** — crypto and routing engine
- **SQLite** — local storage (contacts, outbox, drum bundles)
- **Kivy** — cross-platform UI
- **Buildozer** — Android APK packaging

## Security

- **Kerckhoffs principle:** Security survives the attacker reading everything except the keys.
- **No invented crypto:** We use Reticulum libsodium primitives (Ed25519, X25519) — audited at the libsodium layer.
- **Trust boundaries:** Keys live only at endpoints. Relays are trusted for availability, not privacy. Every transport is untrusted.
- **Core rule:** Relays handle envelopes only. They never decrypt the payload.

## Current Status

- ✅ **Core engine:** Ed25519 identity, SQLite outbox, Reticulum store-and-forward — proven
- ✅ **UI:** Kivy interface with Light/Dark themes, chat bubbles, Luganda/English
- 🚧 **CI:** tests pending fix
- 🚧 **Android APK:** Buildozer packaging pending
- 🚧 **LoRa transport:** RNode integration planned (2–30 km per hop)

## Roadmap

- **Kivy UI** — Nearby, Chats, Profile, Settings
- **CI green** — fix skeleton tests
- **Media sharing** — photos, voice notes (encrypted, chunked)
- **Announce/discovery** — phone finds drum automatically
- **Android APK** — Buildozer CI to signed release on every tag
- **F-Droid** — open-source distribution, no Play Store dependency
- **LoRa transport** — long-haul radio via RNode (2–30 km per hop)

## Install (Developers)

git clone https://github.com/raven9-glitch/zica.git
cd zica

python3 -m venv zica-venv
source zica-venv/bin/activate.fish

pip install -r requirements.txt

# Run the Kivy UI
python app/main_node.py

## License

GPLv3 — see LICENSE file.

## Contact

RSSA Ltd · jovanraven9@gmail.com · github.com/raven9-glitch/zica
