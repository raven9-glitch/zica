# ZICA UI Blueprint v3

**Developed by RSSA Ltd**
**Target:** Android (Kivy now, Flutter later)
**Theme:** Dark (default) + Light. Orange/Blue gradient accents.
**Offline-first:** No CDN, no webfonts, no network calls in the UI itself.

## Global Status Bar
- Left: Radio dot (green pulse when mesh live)
- Center: Mode label: RADIO / RADIO+NET / RADIO ONLY
- Right: NO SIM badge, battery percent

## Tabs (4 total)
1. **Nearby** - Who is near (peers + drums)
2. **Chats** - Conversations + Groups
3. **Profile** - Identity, code, recovery phrase, stats
4. **Settings** - Language, radio-only toggle, recovery, about

## Screen: Nearby
- Title: Abali kumpi / Who is near
- Sub: N peers, M drums
- Row per peer: avatar, name, PAIRED/NEW/GROUP tag, place, distance, signal bars, code short
- Empty state: No one nearby yet. Turn on hotspot or wait for a drum.

## Screen: Chats
- WhatsApp-style list
- Row: avatar, name, last message preview, time, unread badge
- Groups supported (Board/Broadcast mode)

## Screen: Chat Detail
- Header: back, name, place, distance, code short, paired tag
- Bubbles: them (surface), me (gold/orange gradient)
- My bubble tick: sent check, carried circle, delivered double check
- If far: system note No radio road yet, bundle held at the drum
- If far: pink button A bus drum arrives (simulates mule for demo)
- **Media:** Composer has attachment and voice note buttons alongside text input

## Screen: Profile
- Avatar, name, public code
- Stats: Chats, Drums seen, Messages sent
- Recovery phrase (reveal/hide)
- Copy code button

## Screen: Settings
- Language: Luganda / English toggle (live, no restart)
- Radio only toggle (kills all internet even when present)
- Internet boost toggle (sync drums wider when a link appears)
- Recovery phrase: reveal/hide, 12 words, warning: no password reset exists
- About: version, license GPLv3, RSSA Ltd

## States
- mesh_off, mesh_searching, mesh_live, drum_seen
- bundle_queued, bundle_carried, delivered, failed
- blocked, stranger_pending

## Accessibility
- min 44dp touch targets
- large text option
- high contrast (both themes WCAG AA)
- screen reader labels on every button
- respects prefers-reduced-motion

## Strings
- All user text from locales/lg.json and en.json, never hardcoded
