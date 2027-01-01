"""Local, bounded text extraction and retrieval for uploaded PDF documents."""

from __future__ import annotations

from collections import Counter
from io import BytesIO
import re
from typing import Any

from pypdf import PdfReader
from pypdf.errors import PdfReadError


MAX_PDF_PAGES = 100
MAX_EXTRACTED_CHARACTERS = 100_000
MAX_EXCERPTS = 6
MAX_EXCERPT_CHARACTERS = 1_200
WORD_PATTERN = re.compile(r"[a-zA-Z0-9]{3,}")


def query_pdf_document(question: str, document: dict[str, Any] | None) -> dict[str, Any]:
    """Extract text from an in-memory PDF and return bounded relevant excerpts.

    The API layer validates file size and PDF signature. This tool applies its
    own page and extracted-text bounds so it remains safe if reused elsewhere.
    """
    if not document:
        return {"success": False, "error": "No PDF document was provided."}

    pdf_bytes = document.get("content")
    filename = document.get("filename", "document.pdf")
    normalized_question = question.strip()

    if not isinstance(pdf_bytes, bytes) or not pdf_bytes:
        return {"success": False, "error": "The uploaded PDF is empty or invalid."}

    if not normalized_question:
        return {"success": False, "error": "A document question is required."}

    try:
        reader = PdfReader(BytesIO(pdf_bytes), strict=False)
    except (PdfReadError, ValueError, OSError) as error:
        return {"success": False, "error": f"Unable to read this PDF: {error}"}

    page_count = len(reader.pages)
    if page_count == 0:
        return {"success": False, "error": "The PDF contains no pages."}
    if page_count > MAX_PDF_PAGES:
        return {
            "success": False,
            "error": f"The PDF has {page_count} pages; the limit is {MAX_PDF_PAGES}."
        }

    pages: list[dict[str, Any]] = []
    extracted_characters = 0

    try:
        for page_number, page in enumerate(reader.pages, start=1):
            text = _normalize_text(page.extract_text() or "")
            if not text:
                continue

            remaining = MAX_EXTRACTED_CHARACTERS - extracted_characters
            if remaining <= 0:
                break

            text = text[:remaining]
            extracted_characters += len(text)
            pages.append({"page": page_number, "text": text})
    except (PdfReadError, ValueError, OSError) as error:
        return {"success": False, "error": f"Unable to extract PDF text: {error}"}

    if not pages:
        return {
            "success": False,
            "error": "No readable text was found. This may be a scanned or image-only PDF."
        }

    excerpts = _select_excerpts(normalized_question, pages)
    return {
        "success": True,
        "filename": filename,
        "pages": page_count,
        "extracted_characters": extracted_characters,
        "excerpts": excerpts,
    }


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _select_excerpts(question: str, pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return short passages ranked by question-term overlap.

    Summaries use evenly spread source text, while questions use the best
    matching passages. This avoids putting an entire document into the model
    prompt or API response.
    """
    chunks = _chunks_for_pages(pages)
    if not chunks:
        return []

    if _is_summary_request(question):
        selected = _evenly_spaced(chunks, MAX_EXCERPTS)
    else:
        question_words = Counter(_words(question))
        ranked = sorted(
            chunks,
            key=lambda chunk: (
                sum(question_words[word] for word in _words(chunk["text"])),
                -chunk["page"],
            ),
            reverse=True,
        )
        selected = ranked[:MAX_EXCERPTS]

    return [
        {"page": chunk["page"], "text": chunk["text"]}
        for chunk in selected
    ]


def _chunks_for_pages(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    chunks: list[dict[str, Any]] = []
    for page in pages:
        text = page["text"]
        for start in range(0, len(text), MAX_EXCERPT_CHARACTERS):
            chunk = text[start : start + MAX_EXCERPT_CHARACTERS].strip()
            if chunk:
                chunks.append({"page": page["page"], "text": chunk})
    return chunks


def _evenly_spaced(chunks: list[dict[str, Any]], count: int) -> list[dict[str, Any]]:
    if len(chunks) <= count:
        return chunks

    indices = {
        round(index * (len(chunks) - 1) / (count - 1))
        for index in range(count)
    }
    return [chunks[index] for index in sorted(indices)]


def _is_summary_request(question: str) -> bool:
    return any(
        word in question.lower()
        for word in ("summarize", "summary", "overview", "key points", "main points")
    )


def _words(text: str) -> list[str]:
    return [word.lower() for word in WORD_PATTERN.findall(text)]
