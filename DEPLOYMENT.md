# ZICA Organisation Deployment Guide

**For NGOs, clinics, mining companies, aid organisations, and enterprises.**

## When to Deploy ZICA
- Remote field sites with no cellular coverage
- Areas with frequent internet shutdowns
- Secure internal comms that must not traverse corporate servers
- Disaster recovery scenarios

## Network Topology
- **Tier 1**: Android phones (end users)
- **Tier 2**: Local Drums (laptops/Pi at each site)
- **Tier 3**: Gateway (laptop with internet uplink, optional)
- **Tier 4**: Regional LoRa backbone (optional, 2-30 km hops)

## Hardware Requirements
| Role | Device | Cost |
|---|---|---|
| End user | Any Android 7+ phone | $0 (user owns) |
| Local Drum | Laptop or Raspberry Pi 4 | $0-80 |
| Gateway | Laptop with internet | $0 (existing) |
| LoRa node | Heltec V3 + solar + antenna | $40-60 |

## Security Policy
- Keys never leave the device
- Drums handle envelopes only, never decrypt payloads
- All crypto uses audited libsodium primitives (Ed25519, X25519)
- Application layer not yet independently audited (honest status)

## Training Plan
1. Train 5 champions (1 hour each)
2. Champions train 20 users each (30 minutes each)
3. Print 1-page flyers with QR code for APK download
4. Weekly check-in for first month

## Support Tiers
- **Free**: community docs, GitHub issues, Telegram group
- **Paid**: managed drum hosting ($20-50/mo), training ($200-500/deployment), support contract ($100-300/mo)
- **Custom**: USSD gateway, SMS bridge, custom dashboards ($1k+)

## Contact
RSSA Ltd — jovanraven9@gmail.com
