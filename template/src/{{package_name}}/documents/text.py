"""Reads text out of uploaded files and splits it into chunks to search."""

from io import BytesIO
from pathlib import PurePath

from pypdf import PdfReader
from pypdf.errors import PyPdfError

from ..errors import InvalidInputError

MAX_CHARACTERS = 500_000
# The embedding model ignores everything after 512 tokens, which is roughly 2,000 characters.
CHUNK_CHARACTERS = 1_200


def extract_text(filename: str, data: bytes) -> str:
    match PurePath(filename).suffix.lower():
        case ".md" | ".txt":
            try:
                text = data.decode()
            except UnicodeDecodeError as error:
                raise InvalidInputError("The file is not UTF-8 text") from error
        case ".pdf":
            try:
                text = "\n\n".join(page.extract_text() for page in PdfReader(BytesIO(data)).pages)
            except PyPdfError as error:
                raise InvalidInputError("The PDF is damaged or password-protected") from error
        case _:
            raise InvalidInputError("Upload a .md, .txt or .pdf file")

    # Postgres text cannot store NUL characters.
    text = text.replace("\x00", "").replace("\r\n", "\n").strip()
    if not text:
        raise InvalidInputError("The file has no text. Scanned PDFs need OCR first.")
    if len(text) > MAX_CHARACTERS:
        raise InvalidInputError(f"The file has more than {MAX_CHARACTERS:,} characters")
    return text


def split_text(text: str, limit: int = CHUNK_CHARACTERS) -> list[str]:
    """Pack whole paragraphs into chunks. A Markdown heading always starts a new one."""
    chunks: list[str] = []
    current = ""
    for paragraph in (piece for part in text.split("\n\n") for piece in _cut(part.strip(), limit)):
        fits = len(current) + len(paragraph) + 2 <= limit
        # A title directly above another heading would say nothing on its own.
        only_headings = all(line.startswith("#") for line in current.split("\n\n"))
        if current and fits and (only_headings or not paragraph.startswith("#")):
            current += "\n\n" + paragraph
        else:
            if current:
                chunks.append(current)
            current = paragraph
    if current:
        chunks.append(current)
    return chunks


def _cut(paragraph: str, limit: int) -> list[str]:
    """Cut a paragraph that is too long, at a space where possible."""
    pieces: list[str] = []
    while len(paragraph) > limit:
        cut = paragraph.rfind(" ", 1, limit + 1)
        cut = cut if cut > 0 else limit
        pieces.append(paragraph[:cut].strip())
        paragraph = paragraph[cut:].strip()
    if paragraph:
        pieces.append(paragraph)
    return pieces
