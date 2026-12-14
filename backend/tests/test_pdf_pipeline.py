import fitz  # PyMuPDF
import pytest

from app.services.chunker import chunk_pages
from app.services.pdf_extractor import PdfExtractionError, extract_pages, has_extractable_text


def make_pdf_bytes(pages_text: list[str]) -> bytes:
    """Build a minimal real PDF with one page per string, for testing."""
    document = fitz.open()
    for text in pages_text:
        page = document.new_page()
        page.insert_text((72, 72), text, fontsize=11)
    data = document.tobytes()
    document.close()
    return data


def test_extract_pages_returns_one_entry_per_page():
    pdf_bytes = make_pdf_bytes(["First page about tomatoes.", "Second page about potatoes."])
    pages = extract_pages(pdf_bytes)
    assert len(pages) == 2
    assert pages[0]["page_number"] == 1
    assert "tomatoes" in pages[0]["text"]
    assert pages[1]["page_number"] == 2
    assert "potatoes" in pages[1]["text"]


def test_extract_pages_rejects_garbage_bytes():
    with pytest.raises(PdfExtractionError):
        extract_pages(b"this is not a pdf at all")


def test_has_extractable_text_true_for_real_text():
    pages = extract_pages(make_pdf_bytes(["Some real sentence content here that is long enough."]))
    assert has_extractable_text(pages) is True


def test_has_extractable_text_false_for_blank_pdf():
    pages = extract_pages(make_pdf_bytes(["", ""]))
    assert has_extractable_text(pages) is False


def test_chunk_pages_tracks_page_numbers():
    pages = [
        {"page_number": 1, "text": "Tomato late blight causes dark lesions on leaves. It spreads quickly in wet weather."},
        {"page_number": 2, "text": "Remove infected plants promptly. Rotate crops each season to reduce spread."},
    ]
    chunks = chunk_pages(pages)
    assert len(chunks) >= 2
    assert chunks[0].page_number == 1
    assert chunks[-1].page_number == 2


def test_chunk_pages_splits_long_text_into_multiple_chunks():
    long_sentence_block = ". ".join([f"Sentence number {i} about plant disease symptoms" for i in range(200)]) + "."
    pages = [{"page_number": 1, "text": long_sentence_block}]
    chunks = chunk_pages(pages)
    assert len(chunks) > 1
    # Each chunk should respect roughly the target size (with some slack for overlap).
    for chunk in chunks:
        assert len(chunk.text) < 1200


def test_chunk_pages_skips_empty_pages():
    pages = [{"page_number": 1, "text": ""}, {"page_number": 2, "text": "Real content about apples."}]
    chunks = chunk_pages(pages)
    assert len(chunks) == 1
    assert chunks[0].page_number == 2