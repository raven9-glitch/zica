```text
+----------------------------------------------------------+
|                    RSSA LTD PRESENTS                     |
|                                                          |
|                         Z I C A                          |
|                                                          |
|                  ZERO INTERNET CHAT APP                  |
|                                                          |
|           DECENTRALIZED  ENCRYPTED  RESILIENT            |
|                                                          |
|              COMMUNICATION WITHOUT BORDERS               |
+----------------------------------------------------------+
```

# RSSA LTD PRESENTS
## ZICA - Zero Internet Chat App

**A global vision for communication without internet dependency.**

ZICA is an open-source, offline-first communication platform developed by **RSSA Ltd**.
Designed for communities, organizations and individuals worldwide, ZICA makes communication
possible even when conventional internet and cellular infrastructure are unavailable.

**One world. Independent networks. Communication without borders.**

## What Works Today (v0.3.0)
- Ed25519 identity (signatures) + X25519/AEAD message encryption - drums cannot read payloads
- SQLite outbox: queue, dedupe, TTL (30d), receipts, auto-purge
- Reticulum store-and-forward over TCP (laptop-to-laptop, proven)
- Kivy UI: 5 tabs, light/dark toggle, chat bubbles, EN/LG/SW
- Gateway transport selection (LoRa / Wi-Fi / bus), sneakernet USB, crash logging, rate limiting

**Transport honesty:** proven today = Reticulum over TCP. BLE/hotspot = designed, not yet field-tested on two phones. LoRa = config ready, needs hardware (2-10 km typical, up to 30 km hilltop line-of-sight).

## How It Works
1. **Phone-as-server:** devices talk directly over local Wi-Fi/BLE. No SIM, no internet.
2. **Drums:** laptops/Pi hold sealed bundles for offline recipients.
3. **Gateway:** reads headers only (recipient/size/priority), picks the road. Never decrypts.
4. **Updates:** advised via version.json + Drum broadcast; never force-installed.

## Security (personal / free tier)
- Keys never leave your device. No cloud, no account, no tracking.
- Blocklist, rate limiting, TTL auto-purge built in.
- Planned: PIN lock, 24-word recovery, panic-wipe.
- **Not yet independently audited.** libsodium primitives are audited; the app layer is not.

## Platforms
| Platform | Status |
|---|---|
| Android 7+ | Primary (Buildozer) |
| Linux | Works (dev + drum) |
| Windows / macOS | Via GitHub Actions runners |
| iOS | Foreground-only (Apple blocks background mesh) |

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
Built by **RSSA Ltd** and the **ZICA contributors**. See [CONTRIBUTORS.md](CONTRIBUTORS.md).

## License & Brand
- **Code:** AGPLv3 (LICENSE). Forks must stay open.
- **Brand:** ZICA / RSSA Ltd reserved (TRADEMARK.md). Fork the code, not the name.

## Contact
RSSA Ltd - rssauganda@gmail.com - github.com/raven9-glitch/zica
