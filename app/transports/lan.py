"""LAN transport: Hotspot/TCP (wrapper for existing mesh_engine)."""
from core import mesh_engine

def init_lan():
    """Initialize LAN transport."""
    print("LAN: Using existing mesh_engine")
    return mesh_engine
