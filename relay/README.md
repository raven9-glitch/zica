# ZICA Drum

Store-and-forward node. Holds messages for people who are offline.

## Run
    python3 relay/drum.py

First run creates ~/.zica_drum/ with config + identity, then prints the drum code.
Pair that code on each phone (Profile > Pair). Same hotspot or Wi-Fi as the phones.

## Protocol
Store: {"type":"store","to":"<32hex>","text":"..."}
Fetch: {"type":"fetch","for":"<32hex>"}

## Status
Drum side works. Phone-side store/fetch envelopes are the next wiring step.
