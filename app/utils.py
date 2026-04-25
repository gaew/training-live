import io
import os
from urllib.parse import quote
import fitz
import qrcode
from flask import current_app

BAD_WORDS = {
    'ควย', 'เหี้ย', 'fuck', 'shit'
}


def save_pdf_and_count_pages(file_storage, room_slug):
    filename = f'{room_slug}.pdf'
    path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    file_storage.save(path)
    doc = fitz.open(path)
    count = doc.page_count
    doc.close()
    return filename, count


def room_pdf_url(room):
    return f"/pdf/{quote(room.slug)}"


def qr_code_png(data: str) -> bytes:
    img = qrcode.make(data)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return buf.read()


def sanitize_comment(text: str) -> str:
    clean = ' '.join(text.strip().split())
    lowered = clean.lower()
    for w in BAD_WORDS:
        if w in lowered:
            clean = clean.replace(w, '*' * len(w))
            clean = clean.replace(w.capitalize(), '*' * len(w))
    return clean[:400]
