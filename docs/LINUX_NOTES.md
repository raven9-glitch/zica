# LINUX NOTES

Desktop is the reference platform. If it fails here, the code is wrong. If it works here and fails on Android, the platform is the variable.

## Status

| Layer | State | Evidence |
|---|---|---|
| Window and UI render | working | OpenGL 4.6 Mesa, Start application main loop |
| Reticulum node start | working | ENGINE: Node active. Code: 32 hex |
| Announce loop | working | ENGINE: Announced 1..7 |
| Disclaimer and onboarding | working | DISCLAIMER: accepted, ONBOARD: done flag written |
| Send from chat | working | OUTBOX: queued id, CHAT: queued on device only |
| Pair input validation | working | PAIR: need 32 hex chars, got 0 |
| Language toggle | working | SETTINGS: language lg / sw |
| Peer discovery | not verified | needs a second node on the same LAN |

---

## Issue L1 - hardcoded SDL_VIDEODRIVER kills the desktop window

**Observed**
\`\`\`
sdl2 - RuntimeError: b android not available
AttributeError: NoneType object has no attribute clearcolor
\`\`\`
**Mechanism** app/main_node.py set os.environ[SDL_VIDEODRIVER] = android unconditionally at import time, before any Kivy import. On desktop SDL2 then looks for Android display APIs, no window provider initialises, Window becomes None, and the first Window.clearcolor assignment raises.
**Fix** Guard the Android environment block behind ANDROID_PRIVATE or ANDROID_ROOT. On desktop leave SDL_VIDEODRIVER unset or set x11.
**Verified** yes - window opens, Mesa Intel backend reported.
**Note** Deleting ~/.kivy/config.ini and reinstalling Kivy did not help. The override was in application code, not config. Check code before blaming config.

## Issue L2 - Kivy grabs the touchpad as a touchscreen

**Observed** Moving the pointer activated buttons and switched screens without clicking. Log showed:
\`\`\`
[ProbeSysfs] device match: /dev/input/event5
[MTD] range position X is 0 - 2000
\`\`\`
**Mechanism** The probesysfs input provider classified the touchpad as a multitouch device. Motion events were dispatched as touch down events, so hover behaved as press.
**Fix** Comment out the probesysfs, mtdev and hidinput providers in ~/.kivy/config.ini, keeping the sdl2 mouse provider.
**Verified** pending user confirmation

## Issue L3 - refresh timers rebuild widgets under the pointer

**Observed** Labels shifted and text inputs lost focus every 2 to 3 seconds.
**Mechanism** Clock.schedule_interval called refresh, which did clear_widgets and re-added every child. Rebuilding the tree recalculates layout and drops focus.
**Fix** Rebuild only when the underlying data changes. Skip redraw while a TextInput has focus.
**Verified** partial

## Issue L4 - crash logger records normal exits

**Observed** CRASH: Logged on every clean shutdown.
**Mechanism** sys.excepthook catches KeyboardInterrupt and SystemExit, which are normal termination, not defects.
**Fix** Return early for KeyboardInterrupt and SystemExit before writing the log.
**Verified** pending

## Issue L5 - weak method names after monkeypatching

Same root cause as Android Issue 8. See ANDROID_EPIC.md. Renaming a function without updating the attribute name it is assigned to produces a late AttributeError only when the callback fires.

## Issue L6 - benign desktop warnings

These are expected on desktop and are not defects:

\`\`\`
ENGINE: MulticastLock failed: No module named jnius
Could not locate external interface module LocalInterface.py
WARNING: running xinput against an Xwayland server
\`\`\`
jnius is Android only. LocalInterface is an optional RNS example interface. Xwayland warnings come from Kivy probing input devices.

---

## Tooling lessons

- The development shell is **fish**. Bash heredocs (cat > file << EOF) fail with: Expected a string, but found a redirection.
- Bash conditionals (cmd && a || b) fail with: and: command not found. Use cmd; and a; or b.
- Pasting indented Python into an interactive shell loses indentation. Write files with printf, or run a script file.
- Blind regex replacement across a source file corrupted main_node.py once. Always take a backup and run a compile gate before building.

## Run on desktop

\`\`\`fish
cd ~/zica
source ~/zica-venv/bin/activate.fish
python main.py
\`\`\`

## Run the drum

\`\`\`fish
python3 relay/drum.py
\`\`\`
First run creates ~/.zica_drum with config and identity, then prints the drum code. Pair that code on each phone like any contact.
