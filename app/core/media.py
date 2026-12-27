"""Media: Image compression and thumbnails."""
import io

def compress_image(image_path, quality=60, max_size=1920):
    """Compress image to JPEG 60% quality, max 1920px."""
    try:
        from PIL import Image
    except ImportError:
        print("MEDIA: Pillow not installed. Returning raw bytes.")
        with open(image_path, "rb") as f:
            return f.read()
    img = Image.open(image_path)
    if max(img.size) > max_size:
        img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=quality, optimize=True)
    return buf.getvalue()

def generate_thumbnail(image_data, size=50):
    """Generate 50x50 thumbnail from image bytes."""
    try:
        from PIL import Image
    except ImportError:
        print("MEDIA: Pillow not installed.")
        return b""
    img = Image.open(io.BytesIO(image_data))
    img.thumbnail((size, size), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=50)
    return buf.getvalue()
