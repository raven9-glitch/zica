"""Version check: Compare local version with version.json."""
import json
import os

VERSION_FILE = os.path.join(os.path.dirname(__file__), "..", "..", "version.json")

def _parse(v):
    """Parse version string to tuple of ints."""
    parts = v.strip().lstrip("v").split(".")
    return tuple(int(p) for p in parts)

def check_version(current_version):
    """Return UP_TO_DATE, UPDATE_AVAILABLE, or BLOCKED."""
    if not os.path.exists(VERSION_FILE):
        return "UP_TO_DATE"
    with open(VERSION_FILE, "r") as f:
        data = json.load(f)
    latest = data.get("latest", current_version)
    min_required = data.get("min_required", current_version)
    cur = _parse(current_version)
    if cur < _parse(min_required):
        return "BLOCKED"
    if cur < _parse(latest):
        return "UPDATE_AVAILABLE"
    return "UP_TO_DATE"
