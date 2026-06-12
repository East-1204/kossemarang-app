import base64
import hashlib
import io
import platform
import time

import qrcode
from PIL import Image, ImageDraw, ImageFont


def _load_font(size: int, bold: bool = False):
    candidates = []
    system = platform.system()

    if system == "Darwin":
        candidates = [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        ]
    elif system == "Windows":
        candidates = [
            "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        ]
    else:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]

    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def generate_payment_qr(booking_id, amount, nama):
    timestamp = int(time.time())
    token = hashlib.md5(f"{booking_id}{timestamp}".encode()).hexdigest()[:8].upper()

    payment_data = (
        f"KOSSEMARANG|BOOKING:{booking_id}|"
        f"AMOUNT:{amount}|NAME:{nama}|TOKEN:{token}"
    )

    qr = qrcode.QRCode(
        version=2,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=2,
    )
    qr.add_data(payment_data)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#0064D2", back_color="white").convert("RGB")

    final_size = (340, 380)
    final_img = Image.new("RGB", final_size, "white")
    qr_resized = qr_img.resize((300, 300), Image.LANCZOS)
    final_img.paste(qr_resized, (20, 16))

    draw = ImageDraw.Draw(final_img)
    font_sm = _load_font(13, bold=True)
    font_xs = _load_font(10)

    amount_text = f"Rp {amount:,}".replace(",", ".")
    draw.text((170, 328), amount_text, fill="#0064D2", font=font_sm, anchor="mm")
    draw.text((170, 348), f"ID: {booking_id}", fill="#6B7280", font=font_xs, anchor="mm")
    draw.text((170, 366), "Scan untuk membayar", fill="#9CA3AF", font=font_xs, anchor="mm")

    buffer = io.BytesIO()
    final_img.save(buffer, format="PNG")
    buffer.seek(0)
    img_bytes = buffer.getvalue()
    return img_bytes, base64.b64encode(img_bytes).decode(), payment_data
