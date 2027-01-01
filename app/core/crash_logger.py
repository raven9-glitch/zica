"""Crash logger: Log unhandled exceptions to file."""
import sys
import traceback
import os
from datetime import datetime

CRASH_LOG = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica", "crash_log.txt")

def log_crash(exc_type, exc_value, exc_traceback):
    """Write crash details to ~/.zica/crash_log.txt."""
    os.makedirs(os.path.dirname(CRASH_LOG), exist_ok=True)
    with open(CRASH_LOG, "a") as f:
        f.write("\n" + "=" * 60 + "\n")
        f.write("Crash at " + str(datetime.now()) + "\n")
        f.write("=" * 60 + "\n")
        traceback.print_exception(exc_type, exc_value, exc_traceback, file=f)
    print("CRASH: Logged to " + CRASH_LOG)

def install_crash_handler():
    """Install the global exception handler."""
    sys.excepthook = log_crash
    print("CRASH LOGGER: Installed")

if __name__ == "__main__":
    install_crash_handler()
    print("Crash logger ready.")
