"""
DOCUMENT PROCESSOR — The foundation of the whole system.

This is what makes the agent multimodal.
It converts ANY document into a format GPT-4o vision can understand.

For PDFs: converts each page to a base64 image
For images: directly encodes to base64

WHY BASE64?
OpenAI's vision API accepts images as base64 strings.
Base64 is just a way of encoding binary data (images)
as text so it can be sent in a JSON request.
"""

import base64
import fitz  # PyMuPDF
from PIL import Image
import io
import os

def encode_image_to_base64(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def pdf_to_images(pdf_path: str) -> list:
    """
    Converts each PDF page to a base64 encoded image.
    GPT-4o can then READ each page visually — 
    understanding text, tables, charts, everything.
    """
    doc = fitz.open(pdf_path)
    images = []

    for page_num in range(min(len(doc), 10)):  # Max 10 pages
        page = doc[page_num]

        # Render page at 2x resolution for clarity
        mat = fitz.Matrix(2, 2)
        pix = page.get_pixmap(matrix=mat)

        # Convert to PIL Image
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

        # Resize if too large (API limit)
        max_size = 1568
        if max(img.width, img.height) > max_size:
            ratio = max_size / max(img.width, img.height)
            img = img.resize(
                (int(img.width * ratio), int(img.height * ratio)),
                Image.LANCZOS
            )

        # Convert to base64
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
        images.append(b64)

    doc.close()
    return images

def image_to_base64(image_path: str) -> list:
    """Handles direct image uploads — JPG, PNG, etc."""
    img = Image.open(image_path)

    # Convert to RGB if needed
    if img.mode != "RGB":
        img = img.convert("RGB")

    # Resize if too large
    max_size = 1568
    if max(img.width, img.height) > max_size:
        ratio = max_size / max(img.width, img.height)
        img = img.resize(
            (int(img.width * ratio), int(img.height * ratio)),
            Image.LANCZOS
        )

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return [b64]

def process_document(file_path: str) -> tuple:
    """
    Main entry point.
    Detects file type and converts to base64 images.
    Returns (file_type, page_images)
    """
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        print(f"[Processor] Converting PDF to images...")
        images = pdf_to_images(file_path)
        return "pdf", images
    elif ext in [".jpg", ".jpeg", ".png", ".webp"]:
        print(f"[Processor] Processing image file...")
        images = image_to_base64(file_path)
        return "image", images
    else:
        raise ValueError(f"Unsupported file type: {ext}")