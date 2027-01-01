import json, time
import RNS
class DrumClient:
    def __init__(self, engine, outbox):
        self.engine = engine
        self.outbox = outbox
        self.drums = {}
    def is_drum(self, ident, dest_hash):
        try:
            return RNS.Destination.hash(ident, "zica", "drum") == dest_hash
        except Exception:
            return False
    def note(self, dh_hex):
        new = dh_hex not in self.drums
        self.drums[dh_hex] = time.time()
        if new: print("DRUMCLIENT: drum found", dh_hex[:8])
        self.fetch(dh_hex)
    def _send(self, dh_hex, payload, on_packet=None):
        try:
            dh = bytes.fromhex(dh_hex)
            ident = RNS.Identity.recall(dh)
            if ident is None:
                RNS.Transport.request_path(dh)
                return False
            dest = RNS.Destination(ident, RNS.Destination.OUT, RNS.Destination.SINGLE, "zica", "drum")
            link = RNS.Link(dest)
            def est(l):
                if on_packet: l.set_packet_callback(on_packet)
                l.send(json.dumps(payload).encode("utf-8"))
                print("DRUMCLIENT: sent", payload.get("type"))
            link.set_link_established_callback(est)
            return True
        except Exception as e:
            print("DRUMCLIENT: send fail", e)
            return False
    def fetch(self, dh_hex):
        me = RNS.hexrep(self.engine.identity.hash, delimit=False)
        self._send(dh_hex, {"type": "fetch", "for": me}, self._got)
    def _got(self, data, packet):
        try: msg = json.loads(data.decode("utf-8"))
        except Exception: return
        if msg.get("type") == "store":
            src = str(msg.get("from", ""))
            txt = str(msg.get("text", ""))
            if src and txt:
                self.outbox.store_incoming(src, txt)
                print("DRUMCLIENT: got held message from", src[:8])
    def store(self, to_hash, text):
        if not self.drums: return False
        me = RNS.hexrep(self.engine.identity.hash, delimit=False)
        payload = {"type": "store", "to": to_hash, "from": me, "text": text}
        ok = False
        for d in list(self.drums.keys()):
            if self._send(d, payload): ok = True
        if ok: print("DRUMCLIENT: stored at drum for", to_hash[:8])
        return ok
