# ANDROID EPIC

Field journal: running a Reticulum mesh node on Android via python-for-android.

Every entry follows **Observed -> Mechanism -> Fix -> Verified**.
Nothing is marked fixed without a device log to back it.

---

## Status

| Layer | State | Evidence |
|---|---|---|
| APK build | working | Android packaging done, 42 MB, arm64-v8a + armeabi-v7a |
| Install and launch | working | Start application main loop |
| Identity create and persist | working | IDENTITY: private key saved to /data/user/0/.../.zica/identity |
| Identity reload | working | IDENTITY: loaded existing keypair from disk |
| Runtime permissions | working | PERMISSIONS: requested |
| Reticulum node start | working | ENGINE: Node active. Code: 32 hex |
| Announce loop | working | ENGINE: Announced 1..19, every 15 s |
| Disclaimer gate | working | DISCLAIMER: accepted |
| Language toggle | working | SETTINGS: language lg / sw / en |
| Outbox queue | working | OUTBOX: queued id |
| Peer discovery | NOT VERIFIED | no ENGINE: peer line ever observed |
| Two-phone delivery | NOT VERIFIED | never completed end to end |
| Drum store and forward | NOT VERIFIED | drum runs on laptop, phone envelopes untested |

Android build is a **developer preview**. It boots and announces. It has not yet delivered a message between two phones.

---

## Issue 1 - Reticulum writes to a read-only path

**Observed**
\`\`\`
ENGINE: start failed: [Errno 13] Permission denied: /data/.reticulum
\`\`\`
**Mechanism** RNS defaults its config dir to the home directory. On Android the process home resolves to /data, which the app uid cannot write.
**Fix** Pass an explicit configdir under ANDROID_PRIVATE.
\`\`\`python
rdir = os.path.join(os.environ.get(ANDROID_PRIVATE, os.path.expanduser(~)), .reticulum)
RNS.Reticulum(configdir=rdir)
\`\`\`
**Verified** yes - Default config file created in /data/user/0/com.rssa.zica.zica/files/.reticulum/config
**Status** fixed

## Issue 2 - sys.platform lies on Android

**Observed** Platform branches guarded by sys.platform == android never executed.
**Mechanism** CPython on Android reports linux. The reliable signal is the ANDROID_PRIVATE environment variable injected by python-for-android.
**Fix** Detect with ANDROID_PRIVATE, not sys.platform.
**Verified** yes - permission and path branches fire only on device.
**Status** fixed

## Issue 3 - ScreenManager name mismatch crashes on tab tap

**Observed**
\`\`\`
kivy.uix.screenmanager.ScreenManagerException: No Screen with name status
\`\`\`
**Mechanism** Screen registered as name=board while the tab button still requested status. Kivy raises the moment the tab is pressed, roughly 3 s after launch.
**Fix** Register and reference one canonical name; guard navigation with sm.has_screen(name).
**Verified** yes - tab switching no longer raises.
**Status** fixed

## Issue 4 - declared permissions are not granted permissions

**Observed** Bluetooth and Wi-Fi scans silently returned nothing. No SecurityException, no popup.
**Mechanism** buildozer.spec android.permissions only writes the manifest. BLUETOOTH_SCAN, BLUETOOTH_CONNECT and ACCESS_FINE_LOCATION are runtime permissions and need an explicit request.
**Fix** Call request_permissions in on_start.
**Verified** yes - PERMISSIONS: requested appears in logcat.
**Status** fixed

## Issue 5 - MulticastLock rejected

**Observed**
\`\`\`
java.lang.SecurityException: WifiService: Neither user 10325 nor current process
has android.permission.CHANGE_WIFI_MULTICAST_STATE
\`\`\`
**Mechanism** WifiManager.MulticastLock.acquire enforces CHANGE_WIFI_MULTICAST_STATE, which was absent from the manifest. Without the lock the Wi-Fi firmware filters multicast before it reaches the socket.
**Fix** Add CHANGE_WIFI_MULTICAST_STATE to android.permissions, then acquire the lock before RNS startup.
**Verified** no - permission added to spec, ENGINE: MulticastLock acquired not yet observed after rebuild.
**Status** open

## Issue 6 - Stamp worker cannot use multiprocessing

**Observed**
\`\`\`
Stamp generation worker error: [Errno 2] No such file or directory
RNS/Stamps.py line 796 in job
multiprocessing/connection.py line 630 in SocketClient
\`\`\`
**Mechanism** RNS proof-of-work stamps run in a multiprocessing.Manager child. The manager connects over a Unix domain socket. Android does not provide the expected socket path for app processes, so the child dies on connect. The parent survives, so announces continue while stamp generation does not.
**Fix attempted** enable_jobmaster = No in the Reticulum config.
**Verified** no - errors persisted after the config was written.
**Status** open. Candidate direction: a single-process stamp job, or a native implementation.

## Issue 7 - AutoInterface carrier loss

**Observed**
\`\`\`
AutoInterface[Default] Detected possible carrier loss on wlan0: [Errno 1] Operation not permitted
Could not send reverse peering packet to fe80::... on wlan0: [Errno 1] Operation not permitted
Multicast echo timeout for wlan0. Carrier lost.
\`\`\`
**Mechanism** AutoInterface confirms liveness by receiving its own multicast echo. EPERM on the link-local send plus echo timeout means the packets never leave the stack. Consistent with the missing MulticastLock in Issue 5, and with device or ROM level multicast filtering.
**Fix** Depends on Issue 5. Fallback is explicit TCP server and client instead of multicast discovery.
**Verified** no
**Status** open

## Issue 8 - monkeypatched methods break Kivy WeakMethod

**Observed**
\`\`\`
AttributeError: ChatDetailScreen object has no attribute chat_refresh
AttributeError: ChatDetailScreen object has no attribute send3
\`\`\`
**Mechanism** Kivy stores bound callbacks as weak references by method name. Assigning a function under one name while a binding or Clock event references another name leaves a dangling lookup that only fails when the event fires.
**Fix** Assign under the exact name that bindings and timers reference. Grep for the old name before renaming.
**Verified** yes on desktop - send and refresh no longer raise.
**Status** fixed

## Issue 9 - tombstones from other apps misread as ZICA crashes

**Observed** adb monkey reported tombstone_00 through tombstone_31 on launch.
**Mechanism** monkey lists every tombstone on the device, not only ones from the target package. Inspection of tombstone_31 showed Cmdline: com.twitter.android and libwebviewchromium.so, dated months earlier.
**Fix** Read the Cmdline field before attributing a tombstone. Filter logcat by the app pid.
**Verified** yes - the inspected tombstone belonged to another package.
**Status** resolved, not a ZICA defect

## Issue 10 - network stats misread as a socket failure

**Observed** Network stats: elapsed time=76274ms (0ms mobile, 0ms wifi, 76274ms not connected)
**Mechanism** This is monkey reporting device connectivity for the interval, not an app error. The device was simply not associated to Wi-Fi during that run.
**Fix** Associate both phones to one hotspot or router before any discovery test.
**Verified** yes - environmental, not code.
**Status** resolved

---

## OS behaviour map

| Expectation | Actual behaviour on this device | Evidence |
|---|---|---|
| sys.platform identifies Android | reports linux | Issue 2 |
| home directory is writable | resolves to /data, read-only | Issue 1 |
| manifest permissions are enough | runtime request still required | Issue 4 |
| multicast works on Wi-Fi | needs CHANGE_WIFI_MULTICAST_STATE plus MulticastLock | Issue 5 |
| multiprocessing.Manager works | Unix socket connect fails | Issue 6 |
| AutoInterface discovers peers | EPERM on link-local send, echo timeout | Issue 7 |
| tombstones belong to the launched app | monkey lists device-wide tombstones | Issue 9 |

Device: Android 15, ARM64, Mali GPU.

## Build notes

- Package com.rssa.zica.zica, version 0.1, min API 24, target archs arm64-v8a and armeabi-v7a.
- Recipes include python3, kivy, pyjnius, pycryptodome, openssl, rns, plyer.
- Build command: buildozer -v android debug
- Output: bin/zica-0.1-arm64-v8a_armeabi-v7a-debug.apk
- All app storage lives under ANDROID_PRIVATE. Never use expanduser(~) on device.

## Reproducing the open issues

1. Install the APK, launch, accept the disclaimer.
2. adb logcat -s python
3. Issue 5: look for MulticastLock failed and the SecurityException line.
4. Issue 6: wait 60 s, look for Stamp generation worker error.
5. Issue 7: wait 3 min, look for carrier loss and Multicast echo timeout.
6. Discovery: associate a second phone to the same hotspot, run ZICA on both, wait 30 s, grep for ENGINE: peer.

## What evidence would close an entry

A logcat line from a real device, the commit that changed the behaviour, and the exact steps to reproduce. Change Verified to yes only with all three.

---

## Issue 11 - Android sandbox and peer discovery

**Observed** Announces 1 to 19 fired every 15 seconds. No peer line was ever logged on either phone.

**Mechanism** Each Android app runs under its own UID in a sandbox. The Wi-Fi stack filters inbound multicast for power saving unless the app holds a MulticastLock. The lock is granted by the system Wi-Fi service over IPC, and only if the manifest declares CHANGE_WIFI_MULTICAST_STATE. Our manifest lacked it, so the lock request threw SecurityException and inbound multicast stayed filtered. The app could shout but not hear.

**Fix attempted** Added the permission to buildozer.spec and acquired the lock before Reticulum startup.
**Verified** The SecurityException is logged. Acquisition after the fix is not yet confirmed by a log.
**Status** open. Fallback is explicit TCP.

## Issue 12 - Hotspot change crashes the app until data is cleared

**Observed** Phone A hosts a hotspot and Phone B joins it. The app on the hotspot phone crashes. After disconnecting it still will not start. Clearing app data and cache restores launch. Reported by the builder, log capture pending.

**Mechanism, inferred** Hotspot mode switches the active interface from wlan0 to an access-point interface. Sockets and state bound to the old interface become invalid. Clearing data removes the Reticulum config and the identity, which is why a fresh start works. Note the cost, clearing data deletes the identity and contacts.

**Fix** none yet. Workaround is clear data and cache, with the identity loss warning. Proper fix is interface change handling or clean reinitialisation.
**Verified** behavior reported, log pending.
**Status** open.

## Issue 13 - Drum address saves but is never dialed

**Observed** The drum address field in Settings saves without error, yet the phone never connects to the drum.

**Mechanism, code inspection** config.set persists the address correctly. The drum client only learns drums from received announces. No code path dials the saved address over TCP. With multicast blocked, no drum announce arrives, so the saved address is never used.

**Fix** none yet. The saved address is a placeholder for explicit TCP dialing, under development.
**Verified** yes by code inspection. Device log pending.
**Status** open.

## Issue 14 - Raw OS reasons multicast is blocked

**Observed** SecurityException from WifiServiceImpl when acquiring MulticastLock, plus AutoInterface carrier loss with Operation not permitted on wlan0.

**Raw reasons**
- Power saving. The Wi-Fi stack drops multicast frames unless a MulticastLock is held, to protect battery.
- System server enforcement. The lock is granted by the Wi-Fi service in the system server, which checks the calling UID against the manifest permission.
- Sandbox isolation. Apps cannot touch the Wi-Fi driver directly, every privileged network operation goes through a system service.
- Hotspot behaviour. Many phone hotspots isolate clients or drop multicast between them, inferred, not yet proven on our setup.
- Firmware filtering. Some Wi-Fi chips filter multicast below the OS, independent of permissions, inferred.

**Correction** CHANGE_WIFI_MULTICAST_STATE is a normal install-time permission, not a signature permission. The exception happened because the manifest lacked it.
**Verified** the exception and carrier loss are logged. Firmware and hotspot isolation remain inferred.
**Status** open. TCP fallback is the reliable path.

## Issue 15 - Linux node not discovered by phones

**Observed** The Linux desktop announces on the local network. A phone on the same network never lists it.

**Mechanism** Discovery is multicast. The phone cannot receive multicast while the lock is unheld, so the desktop announce never reaches it. The desktop is not doing anything wrong, the receive side is blocked. Both sides must also be on the same local network segment, and hotspot client isolation can break that even when association succeeds.

**Why phones would connect** With a working MulticastLock on the phone, or with explicit TCP where the phone dials the desktop address, discovery and delivery no longer depend on multicast.
**Verified** Linux announces are logged. Phone receive failure is consistent with Issue 11.
**Status** open. TCP fallback under development.

## Issue 16 - Two phones on one hotspot do not connect

**Observed** Phone A hosts, Phone B joins. Both announce. Neither lists the other.

**Mechanism, inferred** Both receive sides are filtered, so neither hears the other. Hotspot client isolation may additionally drop traffic between clients. The announces leave but never arrive.

**Why they would connect** If both hold working locks, each announce is received and the peer shows NEAR. Or one phone runs a TCP server and the other dials it, removing multicast from the path entirely.
**Verified** no. This is the next field test.
**Status** open.
