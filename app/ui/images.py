def pick_image():
    try:
        from plyer import filechooser
        sel = filechooser.open_file(title="Pick image", filters=["*.png", "*.jpg", "*.jpeg"])
        if sel:
            return sel[0]
    except Exception as e:
        print("IMAGE: picker unavailable:", e)
    return None
