"""Smoke test: verify core modules import cleanly."""
import sys
import os

# Add app/core to path so imports work from repo root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app", "core"))

def test_imports():
    import identity
    import contacts
    import outbox
    import mesh_engine
    assert identity is not None
    assert contacts is not None
    assert outbox is not None
    assert mesh_engine is not None
    print("CI PASSED: Core engine loaded successfully.")

if __name__ == "__main__":
    test_imports()
