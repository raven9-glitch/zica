"""Guards: real auto-block + rate limits. Defensive only."""
import time
import contacts

_attempts = {}
RATE_WINDOW = 60
RATE_MAX = 20


def check_sender(hash_code):
    name = contacts.is_known(hash_code)
    if name is None:
        print("GUARDS:", hash_code[:8], "is a stranger - held for review")
        return False
    print("GUARDS:", hash_code[:8], "allowed - paired contact", name)
    return True


def rate_limit(hash_code):
    now = time.time()
    stamps = _attempts.get(hash_code, [])
    stamps = [t for t in stamps if now - t < RATE_WINDOW]
    stamps.append(now)
    _attempts[hash_code] = stamps
    if len(stamps) > RATE_MAX:
        print("GUARDS:", hash_code[:8], "is flooding - throttled")
        return False
    return True


if __name__ == "__main__":
    print("GUARDS: checking a paired contact")
    check_sender("e4a254c5a4ab6992cc1ebdd1f17afb43")
    print("GUARDS: checking a stranger")
    check_sender("ffffffffffffffffffffffffffffffff")
    print("GUARDS: simulating a flood of 25 messages")
    for i in range(25):
        rate_limit("spammer0000000000000000000000000000")
    print("GUARDS: flood test done - last call should say throttled")
