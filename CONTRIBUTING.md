# Contributing to ZICA

## The evidence rule
Every claim in this repo carries a log line. If you report a bug, paste the exact lines. If you fix a bug, paste the lines that prove the fix. No log, no merge for behavior claims.

## Setup, fish

    python -m venv ../zica-venv
    source ../zica-venv/bin/activate.fish
    pip install -r requirements.txt
    python main.py

## Setup, bash

    python -m venv ../zica-venv
    source ../zica-venv/bin/activate
    pip install -r requirements.txt
    python main.py

## Gate before every commit

    python -m compileall -q app main.py gateway.py relay
    python tests/test_smoke.py
    python tests/test_identity.py
    python tests/test_outbox.py
    python tests/test_contacts.py

## Good first contributions
- Reproduce an open issue in docs/ANDROID_EPIC.md on your device and post the log.
- Add or correct Luganda and Swahili strings in app/locales.
- Write a failing test for a bug you found.
- Build the TCP discovery fallback.

## Pull request flow
- Fork, branch, small commits.
- Run the gate and the four tests.
- Describe what changed and paste evidence for behavior changes.
- One topic per PR.

## Shell note
Maintainers develop in fish. Any script added to the repo must run in both fish and bash, or say clearly which one it targets.
