"""Guards: Rate limiting and spam detection."""
import time
from collections import defaultdict

RATE_LIMIT = 10  # messages per minute
_tracker = defaultdict(list)

def check_rate_limit(sender_hash):
    """Return True if sender is within rate limit."""
    now = time.time()
    recent = [t for t in _tracker[sender_hash] if now - t < 60]
    _tracker[sender_hash] = recent
    if len(recent) >= RATE_LIMIT:
        print(f"GUARDS: Rate limit hit for {sender_hash[:8]}")
        return False
    _tracker[sender_hash].append(now)
    return True
