"""Test contacts: get_contacts returns a list."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app", "core"))

def test_contacts():
    import contacts
    rows = contacts.get_contacts()
    assert isinstance(rows, list)
    print("TEST PASSED: contacts ->", len(rows), "contacts")

if __name__ == "__main__":
    test_contacts()
