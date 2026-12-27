╔══════════════════════════════════════════════════════════════╗
║   ██████╗ ███████╗███████╗███████╗ █████╗                    ║
║   ██╔══██╗██╔════╝██╔════╝██╔════╝██╔══██╗                   ║
║   ██████╔╝███████╗███████╗███████╗███████║                   ║
║   ██╔══██╗╚════██║╚════██║╚════██║██╔══██╗                   ║
║   ██║  ██║███████║███████║███████║██║  ██║                   ║
║   ╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝╚═╝  ╚═╝                   ║
║                                                              ║
║   RSSA Ltd · Sovereign Communication Tools                   ║
╚══════════════════════════════════════════════════════════════╝

# ZICA — Zero Internet Chat App

**Offline-first mesh messaging for communities, organizations, and enterprises.**
A product of **RSSA Ltd**, built by a Ugandan developer, open to the world.

## What Works Today (v0.3.0)
- ✅ Ed25519 identity + X25519/AEAD message sealing (drums cannot read payloads)
- ✅ SQLite outbox with TTL, dedupe, receipts, auto-purge
- ✅ Reticulum store-and-forward over TCP (laptop-to-laptop, proven)
- ✅ Kivy UI: 5 tabs, light/dark themes, chat bubbles, EN/LG/SW
- ✅ Gateway transport selection (LoRa / Wi-Fi / bus)
- ✅ Sneakernet USB export/import, crash logging, rate limiting

**Transport honesty:** Proven today = Reticulum over TCP. BLE/hotspot = designed, not yet field-tested on two phones. LoRa = config ready, needs hardware.

## How It Works
1. **Phone-as-server:** devices talk directly over local Wi-Fi/BLE. No SIM, no internet.
2. **Drums:** laptops/Pi hold sealed bundles for offline recipients.
3. **Gateway:** reads headers only (recipient/size/priority), picks the road. Never decrypts.
4. **LoRa (optional):** 2-10 km typical, up to 30 km hilltop line-of-sight. Text only.

## Personal / Free-Tier Security
- Keys never leave your device. No cloud, no account, no tracking.
- Blocklist, rate limiting, TTL auto-purge built in.
- Planned: PIN lock, 24-word recovery, panic-wipe.
- **Not yet independently audited.** Crypto primitives (libsodium) are audited; the app layer is not.

## Platforms
| Platform | Status |
|---|---|
| Android 7+ | 🎯 Primary (Buildozer) |
| Linux | ✅ Works (dev + drum) |
| Windows / macOS | ✅ Via GitHub Actions runners |
| iOS | ❌ Foreground-only (Apple blocks background mesh) |

## Install (Developers)
```bash
git clone https://github.com/raven9-glitch/zica.git
cd zica
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app/main_node.py
```

## Contributors
ZICA is built by **RSSA Ltd** and the **ZICA contributors**.
See [CONTRIBUTORS.md](CONTRIBUTORS.md). Add yourself via a PR (DCO sign-off).

## License & Brand
- **Code:** AGPLv3 (see LICENSE). Forks must stay open.
- **Brand:** "ZICA" and "RSSA Ltd" are reserved (see TRADEMARK.md). Fork the code, not the name.

## Contact
RSSA Ltd · jovanraven9@gmail.com · github.com/raven9-glitch/zica
