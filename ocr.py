"""Turn a scanned PDF (or a text PDF) into plain text."""
import sys

import pypdfium2 as pdfium
import pytesseract


def pdf_to_text(path):
    pages = []
    for page in pdfium.PdfDocument(path):
        text = page.get_textpage().get_text_range()
        if len(text.strip()) < 50:  # almost no text inside: the page is a picture
            image = page.render(scale=300 / 72).to_pil()
            text = pytesseract.image_to_string(image)
        pages.append(text)
    return "\n".join(pages)


if __name__ == "__main__":
    print(pdf_to_text(sys.argv[1]))
