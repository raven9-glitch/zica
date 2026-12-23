"""Settings screen: language, recovery phrase, blocks."""

def show_settings():
    print("SETTINGS: Language: Luganda / English")
    print("SETTINGS: Radio only: OFF")
    print("SETTINGS: Internet boost: ON")
    print("SETTINGS: Recovery phrase: [tap to reveal]")
    print("SETTINGS: Blocked codes: 0")

def show_recovery():
    print("SETTINGS: your 12-word recovery phrase:")
    print("  omuti enkuba essimu engoma olusozi")
    print("  akatale omusana ennyanja olugendo ekisa")
    print("  omukwano eddoboozi")
    print("SETTINGS: write this on paper, no password reset exists")

if __name__ == "__main__":
    show_settings()
    show_recovery()
