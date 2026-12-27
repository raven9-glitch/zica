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

**Offline-first mesh messaging. A product of RSSA Ltd, open to the world.**

## Status (v0.3.0)
**Proven:** Reticulum store-and-forward over TCP; Ed25519 identity + X25519/AEAD sealing (drums cannot read); SQLite outbox with TTL/receipts/auto-purge; Kivy UI (5 tabs, light/dark); EN/LG/SW locales; onboarding; rate limiting; sneakernet USB; crash logger; real profile + local board.

**Scaffold (not wired yet):** gateway transport selection (tested in isolation), BLE, LoRa (needs hardware), media attach, update banner.

**Not yet:** Android APK, two-phone field test, independent security audit.

## How It Works
1. Phone-as-server: local Wi-Fi/BLE, no SIM/internet.
2. Drums hold sealed bundles for offline recipients.
3. Gateway reads headers only, picks the road, never decrypts.

## Security
Keys never leave the device. No cloud/account/tracking. Blocklist + rate limit + TTL built in. **Not yet independently audited.**

## Platforms
| Platform | Status |
|---|---|
| Android 7+ | Primary (Buildozer) |
| Linux | Works (dev + drum) |
| Windows / macOS | CI builds on tag (release.yml) |
| iOS | Foreground-only (Apple blocks background mesh) |

## Install
```bash
git clone https://github.com/raven9-glitch/zica.git
cd zica
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app/main_node.py   # or ./run_linux.sh
```

## Docs
[MANUAL](MANUAL.md) / [SECURITY](SECURITY.md) / [THREAT_MODEL](THREAT_MODEL.md) / [CONTRIBUTING](CONTRIBUTING.md) / [CONTRIBUTORS](CONTRIBUTORS.md) / [PROTOCOL](spec/PROTOCOL.md)

## License & Brand
Code: AGPLv3. Brand ZICA/RSSA Ltd reserved. See [docs/](docs/).

## Contact
RSSA Ltd - rssauganda@gmail.com
