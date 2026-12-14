"""Extract text per page from a PDF, using PyMuPDF (imported as fitz)."""
import fitz  # PyMuPDF


class PdfExtractionError(Exception):
    """Raised when a PDF cannot be opened or read."""


def extract_pages(pdf_bytes: bytes) -> list[dict]:
    """Return a list of {"page_number": int, "text": str} for every page.

    page_number starts at 1 (how humans refer to pages), not 0.
    A page with no extractable text (e.g. a pure image scan) returns an
    empty string for that page rather than failing the whole document.
    """
    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:  # PyMuPDF raises its own exception types
        raise PdfExtractionError(f"Could not open the PDF: {exc}") from exc

    if document.page_count == 0:
        raise PdfExtractionError("The PDF has no pages.")

    pages = []
    for index in range(document.page_count):
        page = document.load_page(index)
        text = page.get_text("text").strip()
        pages.append({"page_number": index + 1, "text": text})

    document.close()
    return pages


def has_extractable_text(pages: list[dict], min_chars: int = 50) -> bool:
    """A rough check for whether this PDF is a real text document rather
    than a scanned image with no text layer. We do not attempt OCR in this
    project; a scanned PDF with no text layer will be rejected with a clear
    message instead of silently producing an empty knowledge base entry.
    """
    total_chars = sum(len(p["text"]) for p in pages)
    return total_chars >= min_chars