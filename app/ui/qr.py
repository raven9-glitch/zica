import os
ZICA_DIR = os.path.join(os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")), ".zica")
def make_qr(code):
    try:
        import qrcode
        os.makedirs(ZICA_DIR, exist_ok=True)
        path = os.path.join(ZICA_DIR, "mycode_qr.png")
        qrcode.make(code).save(path)
        return path
    except Exception as e:
        print("QR: qrcode lib missing, show code text instead:", e)
        return None
