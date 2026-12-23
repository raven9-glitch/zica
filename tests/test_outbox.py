"""Test the outbox. Skeleton prints intent; real asserts come next."""

def test_queue():
    print("TEST: queue a message -> expect status = sent")

def test_dedupe():
    print("TEST: send the same message id twice -> expect one stored")

def test_delivered():
    print("TEST: mark delivered -> expect status = delivered")

def test_ttl():
    print("TEST: expired message -> expect dropped")

if __name__ == "__main__":
    test_queue()
    test_dedupe()
    test_delivered()
    test_ttl()
    print("TEST: all skeleton checks printed")
