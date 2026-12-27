"""Test identity: keypair loads and produces a code."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app", "core"))

def test_identity():
    import identity
    iden = identity.load_identity()
    code = identity.get_code(iden)
    assert len(code) > 0
    print("TEST PASSED: identity ->", code[:8])

if __name__ == "__main__":
    test_identity()
