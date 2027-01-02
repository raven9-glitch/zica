```
+==============================================================+
|                                                              |
|                      RSSA LTD PRESENTS                       |
|                                                              |
|                           Z I C A                            |
|                                                              |
|                    ZERO INTERNET CHAT APP                    |
|                                                              |
|            DECENTRALIZED   ENCRYPTED   RESILIENT             |
|                                                              |
|                COMMUNICATION WITHOUT BORDERS                 |
|                                                              |
+==============================================================+
```

# ZICA

**Zero Internet Chat App.** Messages that travel without internet. Every phone is a node. A laptop can act as a drum, a store-and-forward point that holds messages until the recipient comes near it. No account, no server, no phone number.

Developed by RSSA Ltd, Uganda. GPLv3.

## Status

**v0.2.1 developer preview. Still under development.**

Why this label and not finished. Android blocks the multicast discovery that Reticulum uses to find peers, so two phones have never completed a delivery. The drum runs on a laptop but the phone side of store-and-forward is not yet proven. We ship what is proven and we mark the rest open.

**Nothing in this repository is marked verified without a log to prove it.**

### Works today
- Linux desktop. UI, identity, engine announce, chat send, pair validation, language toggle.
- Android APK. Boots, generates identity, requests permissions, announces to the mesh.
- Drum relay on a laptop. Runs, holds bundles, forwards on request.
- Pairing by manual 32-character code entry, verified in person.
- Outbox queue, board posts, settings and language toggle.

### Under development, not yet verified
- Two-phone message delivery on one hotspot.
- Drum store-and-forward from the phone side.
- QR generation and scanning.
- Delivery receipts, image transfer, BLE, LoRa, group messaging.
- Desktop binary packages. The release workflow is parked to manual trigger and untested.

## Download

### Android APK
Get it from the [Releases page](https://github.com/raven9-glitch/zica/releases/tag/v0.2.1). Download `zica-0.1-arm64-v8a_armeabi-v7a-debug.apk`, about 40 MB, with a published sha256. On the phone, allow install from unknown sources, open the file, install, launch, accept the disclaimer. This is a developer preview. Expect the open issues listed in the epic.

### Linux
Run from source for now. Binary packages are under development.

## Install and run

### Linux, fish
```fish
git clone https://github.com/raven9-glitch/zica
cd zica
python -m venv ../zica-venv
source ../zica-venv/bin/activate.fish
pip install -r requirements.txt
python main.py
```

### Linux, bash
```bash
git clone https://github.com/raven9-glitch/zica
cd zica
python -m venv ../zica-venv
source ../zica-venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Android build from source, fish
```fish
git clone https://github.com/raven9-glitch/zica
cd zica
buildozer -v android debug
adb install bin/zica-0.1-arm64-v8a_armeabi-v7a-debug.apk
adb logcat -s python
```

### Android build from source, bash
```bash
git clone https://github.com/raven9-glitch/zica
cd zica
buildozer -v android debug
adb install bin/zica-0.1-arm64-v8a_armeabi-v7a-debug.apk
adb logcat -s python
```

Buildozer runs on Linux only and fetches the Android SDK and NDK on first build. The `bin` folder is gitignored, so a fresh clone has no APK. Download from Releases or build it.

### Drum relay, fish and bash
```bash
python3 relay/drum.py
```
First run creates `~/.zica_drum` with config and identity, then prints the drum code. Pair that code on each phone like any contact. Phone-side store and fetch is under development.

## Patching and making builds downloadable

For maintainers. Pull the fix, gate it, build it, publish it.

```fish
git pull origin main
python -m compileall -q app main.py gateway.py relay
buildozer -v android debug
gh release upload v0.2.1 bin/zica-0.1-arm64-v8a_armeabi-v7a-debug.apk --clobber
```

```bash
git pull origin main
python -m compileall -q app main.py gateway.py relay
buildozer -v android debug
gh release upload v0.2.1 bin/zica-0.1-arm64-v8a_armeabi-v7a-debug.apk --clobber
```

If the upload times out on a slow line, retry the same upload command. Desktop binaries will follow the same release flow once the parked workflow is proven.

## How to use it today

1. Install and launch. Accept the four step disclaimer.
2. Open Profile. Your full 32-character code is shown. Copy it.
3. Meet the other person. Exchange codes in person. Open Pair, paste their full code, give them a local name, save.
4. Open Nearby. Tap the contact. Type a message. Send.
5. The header shows QUEUED until their node is heard on the network, then NEAR. QUEUED is not an error. It means the message is held for later delivery.

### Troubleshooting
If the app crashes after hotspot changes and will not start again, clearing app data and cache restores launch. **Warning. Clearing app data deletes your identity and contacts. You become a new person on the network and must pair again.** This workaround is documented as Issue 12 in the epic and a proper fix is under development.

## Why phones do not connect yet

Reticulum discovers peers by multicast. Android filters multicast for battery saving unless the app holds a MulticastLock, and the lock needs a manifest permission that was missing. Hotspot mode can also isolate clients from each other. The result is that every phone announces and nobody hears. The full analysis, with logs and raw OS reasons, is in [docs/ANDROID_EPIC.md](docs/ANDROID_EPIC.md), Issues 11 to 16. The planned fallback is explicit TCP, one node serves and the other dials it, no multicast needed. Under development.

## Architecture

- Reticulum for transport, identity and end-to-end encryption.
- Kivy for the UI, one codebase for desktop and Android.
- SQLite for outbox, contacts and board.
- Drum, a laptop Reticulum node holding bundles for offline recipients.

## Repository structure

```text
zica/
├── app/
│   ├── core/          identity, outbox, contacts, mesh_engine, routing, drum_client, board
│   ├── locales/       en.json, lg.json, sw.json
│   ├── transports/    ble, lan, lora stubs
│   ├── ui/            screen modules
│   ├── main_node.py   main UI wiring
│   ├── screens2.py    nearby, onboarding, chat logic
│   └── screens3.py    disclaimer, drum detection
├── relay/drum.py      laptop store-and-forward node
├── docs/              ANDROID_EPIC, LINUX_NOTES, DEPLOYMENT, COMMUNITY
├── spec/              PROTOCOL, PAIRING, GATEWAY designs
├── tests/             CI tests
├── main.py            desktop entry point
├── gateway.py         internet bridge, under development
└── buildozer.spec     Android build config
```

## Docs map

- [docs/ANDROID_EPIC.md](docs/ANDROID_EPIC.md). Every Android failure. Observed, mechanism, fix, verified.
- [docs/LINUX_NOTES.md](docs/LINUX_NOTES.md). Desktop issues and shell tooling lessons.
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md). Organisation deployment guide and service model.
- [docs/COMMUNITY.md](docs/COMMUNITY.md). Community-owned deployment model.
- [MANUAL.md](MANUAL.md). User guide. Target experience, being rewritten to match verified behavior.
- [spec/PAIRING.md](spec/PAIRING.md). Pairing design. Being corrected to the 32-character manual flow.
- [TREE.md](TREE.md). Full repository layout.

## Releases

- [v0.2.1](https://github.com/raven9-glitch/zica/releases/tag/v0.2.1). Current. Linux verified, Android field journal, APK with sha256.
- v0.2.0. Earlier preview.
- Every release ships notes, an APK where applicable, and a sha256. Desktop binaries are under development.

## Roadmap

Ordered. Nothing below starts until the item above it is field verified.

1. Two-phone delivery on one hotspot, via TCP fallback if multicast stays blocked.
2. Drum store-and-forward from a phone.
3. QR generation and scanning.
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
- The application layer is not independently audited.

## Services

ZICA is free and open source. RSSA Ltd is building paid services for organisations. These are planned offers, under development, contact us to shape them.

- Managed drum hosting. We run the drum, you run the phones.
- Training. Train-the-trainer programs for field deployment.
- Support contracts. Priority support and custom integrations.
- Consultation. Architecture review and custom deployments.

Contact rssauganda@gmail.com.

## For developers

ZICA is a real codebase to level up on. Python, Kivy, Reticulum, SQLite, Android via python-for-android.

- Mesh networking. Read app/core/mesh_engine.py and relay/drum.py.
- Android platform limits. Read docs/ANDROID_EPIC.md, then try to close one open issue with a log.
- Offline-first design. Read app/core/outbox.py and app/core/drum_client.py.
- Kivy UI. Read app/main_node.py and app/screens2.py.

Good first contributions. Reproduce an epic issue on your device and post the log. Add a Luganda or Swahili string. Build the TCP fallback. Fork, break, fix, pull request.

## Contributing

The most useful contribution right now is evidence. Run the reproduction steps in the epic and report exact log lines. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

Keys never leave the device. Transport encryption is provided by Reticulum. Honest note, the current drum prototype stores message text in its local database. Envelope-only storage where the drum never sees plaintext is the target design and is under development. No independent audit yet. See [SECURITY.md](SECURITY.md) and [THREAT_MODEL.md](THREAT_MODEL.md).

## Community deployment

ZICA is designed for community-owned infrastructure. A school, clinic, shop or cooperative runs a drum on a laptop or a small board, and the people around it message without data. See [docs/COMMUNITY.md](docs/COMMUNITY.md) and [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Help

- GitHub Issues for bugs and feature requests.
- GitHub Discussions for questions and field reports.
- rssauganda@gmail.com for services and consultation.

## License

GPLv3. See [LICENSE](LICENSE) and [NOTICE](NOTICE). ZICA and RSSA are trademarks of RSSA Ltd. See [docs/TRADEMARK.md](docs/TRADEMARK.md).
