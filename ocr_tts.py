import os
import uuid
from PIL import Image, ImageOps, ImageFilter
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
from gtts import gTTS


def ensure_dir(path):
    if not os.path.isdir(path):
        os.makedirs(path, exist_ok=True)

def preprocess_image_save(input_path, out_path=None, enlarge=True, grayscale=True, denoise=True):
    img = Image.open(input_path)
    if grayscale:
        img = ImageOps.grayscale(img)
    if denoise:
        img = img.filter(ImageFilter.MedianFilter(size=3))
    if enlarge:
        w, h = img.size
        img = img.resize((w * 2, h * 2), Image.LANCZOS)
    if out_path:
        img.save(out_path)
    return img

def image_to_text(image_path, lang='eng', psm=3):
    config = f'--psm {psm}'
    img = preprocess_image_save(image_path)
    text = pytesseract.image_to_string(img, lang=lang, config=config)
    return clean_text(text)

def clean_text(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    cleaned = ' '.join(lines)
    cleaned = ' '.join(cleaned.split())
    return cleaned

def text_to_mp3(text, out_dir='static/audio', lang='en', filename=None):
    ensure_dir(out_dir)
    if not text:
        text = "No text detected in the image."
    if filename is None:
        filename = f"{uuid.uuid4().hex}.mp3"
    out_path = os.path.join(out_dir, filename)
    tts = gTTS(text=text, lang=lang, slow=False)
    tts.save(out_path)
    return out_path