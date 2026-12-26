import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app", "core"))

def test_imports():
    import identity, contacts, outbox, mesh_engine
    assert identity is not None
    assert outbox is not None
    print("CI PASSED: Core engine loaded successfully.")
