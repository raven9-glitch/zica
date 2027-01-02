# Security

## Model
- Identities are Ed25519 keypairs generated and stored on device.
- Transport encryption and authentication come from Reticulum.
- There is no server and no account. Nothing to breach centrally.

## Honest current state
- The drum prototype stores message text in a local SQLite file on the drum machine. Envelope only storage, where the drum never sees plaintext, is the target design and is under development.
- The application layer has not been independently audited.
- Nearby devices can observe that a node is transmitting and its public code. Content stays encrypted.

## Key handling
- The private key never leaves the device by design.
- There is no recovery. Losing the device loses the identity.
- Clearing Android app data deletes the identity and the contacts.

## Reporting
- Email rssauganda@gmail.com with the subject SECURITY.
- Do not open public issues for live vulnerabilities.
- Include steps and logs. We follow the evidence rule too.

## Scope today
- In scope. Text messages, pairing, outbox, drum hold and forward.
- Out of scope until built. Images, groups, QR, receipts.
