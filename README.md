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

# ZICA

**Zero Internet Chat App.** Messages that travel without internet.

Every phone is a node. A laptop can act as a drum: a store-and-forward point that holds messages until the recipient comes near it. No account, no server, no phone number.

Developed by RSSA Ltd, Uganda. GPLv3.

## Status - v0.2.1 developer preview

| Platform | State |
|---|---|
| Linux desktop | UI, identity, engine, chat send, pair, settings all run. Peer delivery not yet field tested. |
| Android | Boots, generates identity, requests permissions, announces. **Peer discovery and two-phone delivery not yet verified.** |
| Drum relay | Runs on a laptop, holds and forwards bundles. Phone-side envelopes untested. |

This is not a finished messenger. It is a working foundation with the hard platform problems documented instead of hidden.

## Read the field journals

- [docs/ANDROID_EPIC.md](docs/ANDROID_EPIC.md) - every Android failure: observed, mechanism, fix, verified.
- [docs/LINUX_NOTES.md](docs/LINUX_NOTES.md) - desktop issues and shell tooling lessons.
- [TREE.md](TREE.md) - repository layout.

Nothing in those docs is marked fixed without a log to prove it.

## Quick start - Linux

\`\`\`fish
git clone https://github.com/raven9-glitch/zica
cd zica
python -m venv ../zica-venv
source ../zica-venv/bin/activate.fish
pip install -r requirements.txt
python main.py
\`\`\`

## Quick start - Android

\`\`\`fish
buildozer -v android debug
adb install bin/zica-0.1-arm64-v8a_armeabi-v7a-debug.apk
adb logcat -s python
\`\`\`
Or grab the APK from [Releases](https://github.com/raven9-glitch/zica/releases).

## Quick start - drum

\`\`\`fish
python3 relay/drum.py
\`\`\`
Prints a 32-character drum code. Pair it on each phone.

## How pairing works

1. Two people meet in person.
2. Each opens Profile and shows their full 32-character code.
3. Each saves the other code with a local name.
4. The name never leaves the device. Only the code is ever transmitted.

A saved contact shows **QUEUED** until their node is heard on the network, then **NEAR**. QUEUED is not an error - it means the message is held for later delivery.

## Architecture

- **Reticulum** for transport, identity and end-to-end encryption.
- **Kivy** for the UI, one codebase for desktop and Android.
- **SQLite** for outbox, contacts and board.
- **Drum** - a laptop Reticulum node holding bundles for offline recipients.

## Roadmap

Ordered. Nothing below starts until the item above it is field verified.

1. Two-phone message delivery on one hotspot.
2. Drum store and forward from a phone.
3. QR generation and scanning for pairing.
4. Delivery receipts.
5. Image transfer via chunked resources.
6. BLE transport.
7. LoRa via RNode hardware.
8. Group messaging.

## Known limits

- No password reset and no account recovery. Lose the device, lose the identity.
- Android multicast discovery is unresolved. See the epic.
- Radio range is limited. Delivery can take hours.
- Message content is encrypted, but nearby devices can observe that you are transmitting.

## Contributing

The most useful contribution right now is **evidence**. Run the reproduction steps in the epic on your device and report the exact log lines. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

GPLv3. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
