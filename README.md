# ZICA — Zero Internet Chat App

Offline-first mesh messaging for Uganda. Messages that keep moving when the internet stops.

## The problem

Uganda shut the internet in January 2021 and January 2026. When the net goes off, communication dies. ZICA keeps it alive.

## How it works

- Phones talk directly over hotspot and Bluetooth (no SIM, no airtime, no internet)
- Each phone is a node: it receives, holds, and forwards sealed bundles
- Drums (relays) hold bundles for people who are not around yet
- The drum cannot read the bundles. Envelopes only, never letters.

## The stack

- Python 3 + Reticulum (crypto and routing engine)
- SQLite for local storage
- Kivy for the Android UI (later)
- Transports: Wi-Fi hotspot (v0), BLE (v1), LoRa (v2)

## Languages

Luganda and English, from day one.

## Status

Skeleton phase. Every module prints its intent. Real wiring comes next.

## License

GPLv3 (planned)
