import RNS, time, threading, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from core import identity, outbox, contacts, received
class MeshEngine:
    aspect_filter = "zica"
    def __init__(self):
        self.identity = identity.load_identity()
        self.my_code = identity.get_code(self.identity)
        self.destination = None
        self.running = False
        self.thread = None
        self.peers = {}
    def start(self):        # Acquire multicast lock for Android
        try:
            from jnius import autoclass
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            activity = PythonActivity.mActivity
            wm = activity.getSystemService('wifi')
            self._mlock = wm.createMulticastLock('zica')
            self._mlock.acquire()
            print('ENGINE: MulticastLock acquired')
        except Exception as e:
            print('ENGINE: MulticastLock failed (desktop?):', e)

        # Write config with jobmaster disabled
        rdir = os.path.join(os.environ.get('ANDROID_PRIVATE', os.path.expanduser('~')), '.reticulum')
        os.makedirs(rdir, exist_ok=True)
        cfg_path = os.path.join(rdir, 'config')
        if not os.path.exists(cfg_path):
            cfg_text = ('[reticulum]' + chr(10) +
                '  enable_transport = No' + chr(10) +
                '  share_instance = No' + chr(10) +
                '  enable_jobmaster = No' + chr(10) +
                '' + chr(10) +
                '[logging]' + chr(10) +
                '  loglevel = 4' + chr(10) +
                '' + chr(10) +
                '[interfaces]' + chr(10) +
                '  [[Default]]' + chr(10) +
                '    type = AutoInterface' + chr(10) +
                '    enabled = Yes' + chr(10))
            with open(cfg_path, 'w') as f: f.write(cfg_text)
            print('ENGINE: config written with jobmaster disabled')
        RNS.Reticulum(configdir=rdir)

        self.destination = RNS.Destination(self.identity, RNS.Destination.IN, RNS.Destination.SINGLE, "zica", "node")
        self.destination.set_link_established_callback(self.link_established)
        RNS.Transport.register_announce_handler(self)
        self.running = True
        self.thread = threading.Thread(target=self.run_loop, daemon=True)
        self.thread.start()
        print("ENGINE: Node active. Code:", self.my_code)
    def run_loop(self):
        n = 0
        time.sleep(2)
        while self.running:
            try:
                self.destination.announce()
                n += 1
                print("ENGINE: Announced", n)
            except Exception as e:
                print("ENGINE: announce failed", e)
            time.sleep(15)
    def received_announce(self, destination_hash, announced_identity, app_data):
        try:
            dh = RNS.hexrep(destination_hash, delimit=False)
            ih = RNS.hexrep(announced_identity.hash, delimit=False)
            if ih == RNS.hexrep(self.identity.hash, delimit=False):
                return
            name = dh[:8]
            for c in contacts.get_contacts():
                if c[0] in (dh, ih):
                    name = c[1]
                    break
            self.peers[dh] = {"name": name, "identity_hash": ih, "destination_hash": dh, "last_seen": time.time()}
            print("ENGINE: peer", name)
        except Exception as e:
            print("ENGINE: announce handler error", e)
    def link_established(self, link):
        link.set_packet_callback(self.handle_packet)
        print("ENGINE: link established")
    def handle_packet(self, data, packet):
        try:
            text = data.decode('utf-8')
            sender = ''
            try:
                ident = packet.link.get_remote_identity()
                if ident is not None:
                    sender = RNS.hexrep(ident.hash, delimit=False)
            except Exception:
                pass
            if not sender:
                try: sender = RNS.hexrep(packet.link.destination.hash, delimit=False)
                except Exception: sender = 'unknown'
            outbox.store_incoming(sender, text)
            print('ENGINE: incoming from', sender[:8], text[:40])
        except Exception as e:
            print('ENGINE: packet error', e)

    def send_message(self, destination_hash_hex, text):
        try:
            dh = bytes.fromhex(destination_hash_hex)
            ident = RNS.Identity.recall(dh)
            if ident is None:
                RNS.Transport.request_path(dh)
                outbox.queue_message(destination_hash_hex, text)
                return False
            dest = RNS.Destination(ident, RNS.Destination.OUT, RNS.Destination.SINGLE, "zica", "node")
            link = RNS.Link(dest)
            link.set_link_established_callback(lambda l: l.send(text.encode("utf-8")))
            outbox.queue_message(destination_hash_hex, text)
            return True
        except Exception as e:
            print("ENGINE: send failed", e)
            return False
    def get_peers(self):
        return self.peers
    def stop(self):
        self.running = False
