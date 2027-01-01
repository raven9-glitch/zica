"""Test outbox: queue + history round-trip."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app", "core"))

def test_outbox():
    import outbox
    h = "ci_test_hash_0001"
    outbox.queue_message(h, "hello from CI")
    hist = outbox.get_history(h)
    assert any("hello from CI" in str(row[1]) for row in hist)
    print("TEST PASSED: outbox round-trip")

if __name__ == "__main__":
    test_outbox()
