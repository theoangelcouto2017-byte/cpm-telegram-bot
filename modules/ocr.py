import pytesseract
from PIL import Image

def leer_texto(path):
    try:
        return pytesseract.image_to_string(Image.open(path), lang="eng")
    except Exception as e:
        return f"OCR error: {e}"

def buscar_texto(path, palabra):
    txt = leer_texto(path).lower()
    return palabra.lower() in txt
