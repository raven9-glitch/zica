# ZICA Pairing Flow

Corrected to v0.2.1 behavior. How a father knows it is really his daughter.

## Current flow, verified
- Both people open Pair in person.
- Each shows their full 32 character identity code from Profile.
- Each pastes the other code and saves a local name.
- The name lives only on your phone. The network sees codes only.
- Pairing validates length 32 and hex characters and rejects anything else.

## Identity code vs destination
- The 32 character code is the identity hash. Who you are. Permanent.
- Messages travel to a destination hash derived from the identity plus the app name.
- The app resolves identity to destination from live announces. That is why a paired person shows QUEUED until heard.

## Why an impostor fails
- An impostor can copy the name but never the private key.
- A fake account gets a new code so it shows up as a stranger.
- Signing requires the private key which never leaves the device.

## Not in this version
- QR show is under development. QR scan is not implemented.
- 16 hex fingerprint is wrong. The code is 32 hex.
- 12 word recovery phrase does not exist. There is no recovery. Back up the identity file manually if you have file access.
