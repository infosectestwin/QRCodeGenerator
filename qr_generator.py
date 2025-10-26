# Generate images
import qrcode
from PIL import Image, ImageDraw
import numpy as np
from PySide6.QtWidgets import QMessageBox


class QRGenerator:
    def __init__(self, data, style="square", p_size=10):
        self.data = data
        self.style = style
        self.p_size = p_size

    def generate_qr(self,logo_path=None):
        # Step 1: Generate the QR matrix (True = black, False = white)
        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H,border=2, box_size=self.p_size)
        qr.add_data(self.data)
        qr.make(fit=True)
        matrix = qr.get_matrix()

        # Step 2: Create a blank white image
        img_size = len(matrix) * self.p_size
        img = Image.new("RGB", (img_size, img_size), "white")
        draw = ImageDraw.Draw(img)

        # Step 3: Draw modules with selected style
        for y, row in enumerate(matrix):
            for x, cell in enumerate(row):
                if cell:  # black module
                    x0 = x * self.p_size
                    y0 = y * self.p_size
                    x1 = x0 + self.p_size
                    y1 = y0 + self.p_size

                    if self.style == "square":
                        draw.rectangle((x0, y0, x1, y1), fill="black")

                    elif self.style == "round":
                        # Rounded rectangle (slightly softened edges)
                        r = self.p_size // 3
                        draw.rounded_rectangle((x0, y0, x1, y1), radius=r, fill="black")

                    elif self.style == "circle":
                        draw.ellipse((x0, y0, x1, y1), fill="black")
        if logo_path:
            try:
                logo = Image.open(logo_path).convert("RGBA")
                qr_w, qr_h = img.size
                logo_size = qr_w // 4
                logo = logo.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
                pos = ((qr_w - logo_size) // 2, (qr_h - logo_size) // 2)
                img.paste(logo, pos, mask=logo)
            except Exception as e:
                print(f"⚠️ Error loading logo: {e}")

        return img

    def round_qr(self, img):
        img = img.convert("RGBA")
        data = np.array(img)
        h, w = data.shape[:2]
        mask = Image.new("L", (w, h), 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle([(0, 0), (w, h)], radius=5, fill=255)
        img.putalpha(mask)
        return img

    def circular_qr(self, img):
        w, h = img.size
        mask = Image.new("L", (w, h), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, w, h), fill=255)
        result = Image.new("RGBA", (w, h))
        result.paste(img, (0, 0), mask)
        return result
