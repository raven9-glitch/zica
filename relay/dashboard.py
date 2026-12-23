"""Dashboard: monitor the drum. Envelopes only, never letters."""

def show_status():
    print("DASHBOARD: drum number 1 status")
    print("  peers seen: 4")
    print("  sealed bundles held: 3")
    print("  bundles delivered today: 12")
    print("  uptime: 2 hours")
    print("  disk used: 40 KB")

def show_note():
    print("DASHBOARD: you see envelopes, never letters")
    print("DASHBOARD: the drum cannot read any message")

if __name__ == "__main__":
    show_status()
    show_note()
