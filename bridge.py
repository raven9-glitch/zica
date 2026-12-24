"""ZICA FastAPI Bridge: Connects Flutter to the Python Engine."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "core"))
import identity, contacts, outbox

app = FastAPI(title="ZICA Bridge")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"status": "ZICA Bridge is alive"}

@app.get("/identity")
def get_identity():
    iden = identity.load_identity()
    return {"code": identity.get_code(iden)}

@app.get("/contacts")
def get_contacts():
    peers = contacts.get_contacts()
    return [{"hash": h, "name": n, "paired": p} for h, n, p in peers]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
