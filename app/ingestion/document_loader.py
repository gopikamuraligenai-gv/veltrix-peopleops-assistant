
from pathlib import Path
import io
import os

import pymupdf
import pytesseract
from PIL import Image
from docx import Document
from bs4 import BeautifulSoup
import markdown


# Cross-platform Tesseract OCR configuration
tesseract_path = os.getenv(
    "TESSERACT_CMD",
    "tesseract"
)

pytesseract.pytesseract.tesseract_cmd = tesseract_path


def load_pdf(file_path: Path) -> str:
    """Extract text from PDF, using OCR for scanned pages."""

    extracted_pages = []

    with pymupdf.open(file_path) as pdf:

        for page_number, page in enumerate(pdf):

            page_text = page.get_text("text").strip()

            # Use OCR when normal PDF extraction returns no text
            if not page_text:

                print(
                    f"OCR processing: {file_path.name}, "
                    f"page {page_number + 1}"
                )

                pix = page.get_pixmap(
                    matrix=pymupdf.Matrix(2, 2)
                )

                image_bytes = pix.tobytes("png")

                image = Image.open(
                    io.BytesIO(image_bytes)
                )

                page_text = pytesseract.image_to_string(
                    image,
                    lang="eng"
                ).strip()

            extracted_pages.append(page_text)

    return "\n".join(extracted_pages)


def load_docx(file_path: Path) -> str:
    """Extract text from DOCX documents."""

    document = Document(file_path)

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    return "\n".join(paragraphs)


def load_html(file_path: Path) -> str:
    """Extract readable text from HTML documents."""

    html_content = file_path.read_text(
        encoding="utf-8"
    )

    soup = BeautifulSoup(
        html_content,
        "html.parser"
    )

    return soup.get_text(
        separator="\n",
        strip=True
    )


def load_markdown(file_path: Path) -> str:
    """Convert Markdown to HTML and extract readable text."""

    markdown_content = file_path.read_text(
        encoding="utf-8"
    )

    html_content = markdown.markdown(
        markdown_content
    )

    soup = BeautifulSoup(
        html_content,
        "html.parser"
    )

    return soup.get_text(
        separator="\n",
        strip=True
    )


def load_document(file_path: Path) -> str:
    """Identify document format and call the appropriate loader."""

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        return load_pdf(file_path)

    elif extension == ".docx":
        return load_docx(file_path)

    elif extension == ".html":
        return load_html(file_path)

    elif extension == ".md":
        return load_markdown(file_path)

    else:
        raise ValueError(
            f"Unsupported document format: {extension}"
        )
