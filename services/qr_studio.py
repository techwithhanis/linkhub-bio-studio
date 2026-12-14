"""QR Code PNG generator utility using qrcode + Pillow."""

from __future__ import annotations

import io
import qrcode


def generate_qr_png(data: str, box_size: int = 8) -> bytes:
    """Render a PNG QR code for the given URL or text."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=max(3, min(box_size, 20)),
        border=2,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f172a", back_color="#ffffff")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
