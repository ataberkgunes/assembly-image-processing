import tkinter as tk
from PIL import Image, ImageDraw, ImageGrab, ImageOps
import app as application

# The temporary Linux capture build uses GCC's Microsoft x64 ABI attribute.
# The Windows-only subprocess flag is disabled for this capture session.
application.subprocess.CREATE_NO_WINDOW = 0
root = tk.Tk()
root.geometry("1200x800+20+20")
app = application.ImageProcessingApp(root)
root.geometry("1200x800+20+20")
application.messagebox.showerror = lambda title, message: (_ for _ in ()).throw(RuntimeError(message))

image = Image.new("L", (420, 320))
draw = ImageDraw.Draw(image)
for x in range(image.width):
    value = 30 + x * 180 // (image.width - 1)
    draw.line((x, 0, x, image.height), fill=value)
draw.rectangle((32, 40, 388, 278), outline=240, width=3)
draw.ellipse((65, 70, 220, 225), fill=210, outline=20, width=3)
draw.polygon([(250, 80), (360, 215), (230, 215)], fill=45, outline=240)
for index, gray in enumerate((0, 51, 102, 153, 204, 255)):
    draw.rectangle((65 + 48 * index, 246, 112 + 48 * index, 265), fill=gray)

app.original_image = image
app.show_image(image, app.original_label, original=True)
app.image_info.set("Synthetic demo | 420 x 320 | 134,400 pixels")
app.apply_filter()
assert app.processed_image is not None
assert app.processed_image.tobytes() == ImageOps.invert(image).tobytes()
assert "PASSED" in app.status.get()
root.update_idletasks()
root.update()
x, y = root.winfo_rootx(), root.winfo_rooty()
screenshot = ImageGrab.grab(bbox=(x, y, x + root.winfo_width(), y + root.winfo_height()))
assert len(screenshot.getcolors(2000000)) > 10
screenshot.save("docs/screenshot.png")
root.destroy()
