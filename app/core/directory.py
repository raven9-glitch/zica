import contacts, chatops
COLORS = [(1,0.541,0,1),(0.118,0.565,1,1),(0.24,0.86,0.52,1),(0.545,0.361,0.965,1)]
def list_peers():
    try:
        rows = contacts.get_contacts()
    except Exception:
        rows = []
    out = []
    i = 0
    for r in rows:
        try:
            h, n, paired = r[0], r[1], r[2]
        except Exception:
            continue
        if chatops.is_blocked(h):
            continue
        out.append({"name": n, "color": COLORS[i % 4], "tag": "PAIRED" if paired else "NEW", "place": "local", "dist": "--", "strength": 3, "code": str(h)[:8]})
        i += 1
    return out
