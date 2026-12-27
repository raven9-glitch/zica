# ZICA Gateway Architecture

## The Three Roles

| Role | What it does | Where it runs |
|---|---|---|
| **Phone** | Sends/receives messages, holds keys | Android |
| **Drum** | Holds sealed bundles for offline recipients | Laptop / Pi |
| **Gateway** | Picks the right transport for each bundle | Laptop / Pi |

## The Core Rule
**The Gateway reads HEADERS only. It never decrypts payloads.**

A bundle header contains:
- `id`: unique bundle ID
- `to_hash`: recipient public key hash
- `size`: payload size in bytes
- `priority`: 0 = normal, 1 = urgent

The payload is sealed with the recipient public key. Only the recipient can open it.

## Transport Selection Logic

```
if size <= 200 bytes:
    road = LoRa        # text only, long range
elif size <= 5 MB:
    road = Wi-Fi       # images, files, short range
else:
    road = Bus         # physical sneakernet for huge files
```

## Why This Matters
- **No single point of failure**: if LoRa is down, Wi-Fi carries the load
- **No wasted bandwidth**: never force a photo through LoRa
- **No central server**: any Drum can become a Gateway
- **Transport-independent**: new tech in 5 years = add interface, no rewrite

## Honest Limits
- No software bypasses physics. If no road exists, the message waits.
- LoRa range: 2-10 km typical, up to 30 km hilltop line-of-sight
- Wi-Fi range: ~100 m
- Bus range: unlimited, but latency = hours/days

## Running the Gateway
```bash
python gateway.py
```

The Gateway will:
1. Create `~/.zica/drum.db`
2. Listen for sealed bundles
3. Route each bundle to the right transport
4. Purge bundles after delivery
