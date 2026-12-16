
import fitz
import pytesseract
from PIL import Image
from pathlib import Path

# Change this path if Tesseract is installed elsewhere
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

def read_document(file_path):

    file_path = Path(file_path)

    if file_path.suffix.lower() == ".pdf":
        document = fitz.open(file_path)

        text = ""

        for page in document:
            text += page.get_text()

        document.close()

        return text

    elif file_path.suffix.lower() in [".png", ".jpg", ".jpeg"]:
        image = Image.open(file_path)
        return pytesseract.image_to_string(image)

    else:
        return ""
