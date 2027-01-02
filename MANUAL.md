# ZICA User Manual

Developed by RSSA Ltd. Covers v0.2.1 developer preview.
Rule of this manual. Every step here has been observed working. Anything not working yet is marked UNDER DEVELOPMENT.

## 1 First run
- Install the APK from Releases, or run on Linux with python main.py
- Launch. The disclaimer shows in four steps. Read and accept, or decline and exit.
- On first launch a new identity is created and saved on the device. There is no account and no server.
- Open Profile to see your code. It is 32 characters. Use the Copy button. Do not retype it.

## 2 Pairing a person
- Meet in person.
- Each person copies their full 32 character code and gives it to the other.
- Open Pair, paste the full code, type a local name, save.
- The name stays on your device. Only the code travels.
- UNDER DEVELOPMENT. QR show and scan. Today pairing is manual code entry.

## 3 Nearby
- Shows paired people and anyone heard on the network.
- Toggle Show to filter ALL then NEAR then PAIRED.
- Info line shows your code, peers heard, paired count, queued messages.
- NEAR means the other node was heard recently and a message can go now.
- QUEUED means not heard yet. Messages you send are held on your device until heard or carried by a drum.
- Tap a row to open the chat.

## 4 Chat
- Type and send. Sent messages show in the thread with their status.
- If the peer is NEAR the message goes direct on the local network.
- If QUEUED it waits in your outbox.
- UNDER DEVELOPMENT. Delivery receipts, images, group chat.

## 5 Board
- Public posts kept 24 hours on the device.
- UNDER DEVELOPMENT. Board sync between devices.

## 6 Settings
- Language. English, Luganda, Swahili.
- Theme colors.
- Radio only flag saves your preference. UNDER DEVELOPMENT. LoRa radio is not configured yet so the flag does not switch radios today.

## 7 Drum
- A drum is a laptop running relay/drum.py at a fixed place like a shop or a school.
- Pair the drum code like any contact.
- UNDER DEVELOPMENT. Automatic store and fetch of your queued messages at the drum. The drum runs and holds bundles today, phone side wiring is in progress.

## 8 If something breaks
- App crashes after hotspot changes and will not reopen. Clear app data and cache. WARNING this deletes your identity and contacts. You become a new person and must pair again.
- Pair rejects your code. It needs exactly 32 hex characters. Use Copy, not retyping.
- Nothing appears in Nearby. Both devices must join the same hotspot or router. Discovery is under development, see docs/ANDROID_EPIC.md.

## 9 What ZICA will never do
- No password reset. No account recovery. No 12 word phrase exists in this version. Back up your identity file yourself if you can reach it.
- Nobody can read your messages for you, including RSSA. There is no server to ask.
