from io import BytesIO

from pypdf import PdfReader
from docx import Document


# =====================================================
# Text Cleaning
# =====================================================

def clean_text(text: str) -> str:
    """
    Clean extracted text while preserving its content.
    """

    if not text:
        return ""

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove excessive spaces
    lines = []

    for line in text.split("\n"):
        line = " ".join(line.split())

        if line:
            lines.append(line)

    return "\n".join(lines).strip()


# =====================================================
# PDF Extraction
# =====================================================

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extract text from all pages of a PDF file.
    """

    if not file_bytes:
        raise ValueError("The PDF file is empty.")

    try:
        pdf_file = BytesIO(file_bytes)
        reader = PdfReader(pdf_file)

    except Exception as error:
        raise ValueError(
            f"Unable to read PDF file: {error}"
        )

    text_parts = []

    # Read every page
    for page_number, page in enumerate(reader.pages, start=1):

        try:
            page_text = page.extract_text()

            if page_text:
                text_parts.append(
                    f"[Page {page_number}]\n{page_text}"
                )

        except Exception:
            # Continue reading the remaining pages
            continue

    extracted_text = "\n\n".join(text_parts)

    return clean_text(extracted_text)


# =====================================================
# DOCX Extraction
# =====================================================

def extract_text_from_docx(file_bytes: bytes) -> str:
    """
    Extract text from a complete DOCX file.

    Includes:
    - Paragraphs
    - Tables
    """

    if not file_bytes:
        raise ValueError("The DOCX file is empty.")

    try:
        docx_file = BytesIO(file_bytes)
        document = Document(docx_file)

    except Exception as error:
        raise ValueError(
            f"Unable to read DOCX file: {error}"
        )

    text_parts = []

    # -------------------------------------------------
    # Extract paragraphs
    # -------------------------------------------------

    for paragraph in document.paragraphs:

        paragraph_text = paragraph.text.strip()

        if paragraph_text:
            text_parts.append(paragraph_text)

    # -------------------------------------------------
    # Extract tables
    # -------------------------------------------------

    for table_number, table in enumerate(
        document.tables,
        start=1
    ):

        text_parts.append(
            f"[Table {table_number}]"
        )

        for row in table.rows:

            row_cells = []

            for cell in row.cells:

                cell_text = clean_text(
                    cell.text
                )

                if cell_text:
                    row_cells.append(cell_text)

            if row_cells:
                text_parts.append(
                    " | ".join(row_cells)
                )

    extracted_text = "\n".join(text_parts)

    return clean_text(extracted_text)


# =====================================================
# TXT Extraction
# =====================================================

def extract_text_from_txt(file_bytes: bytes) -> str:
    """
    Extract text from a TXT file.
    """

    if not file_bytes:
        raise ValueError("The TXT file is empty.")

    # Try UTF-8 first
    try:
        text = file_bytes.decode("utf-8")

    except UnicodeDecodeError:

        # Fallback for common Windows text files
        try:
            text = file_bytes.decode("cp1252")

        except UnicodeDecodeError:
            text = file_bytes.decode(
                "latin-1",
                errors="replace"
            )

    return clean_text(text)


# =====================================================
# Main Extractor
# =====================================================

def extract_text(
    file_bytes: bytes,
    mime_type: str
) -> str:
    """
    Extract text from a supported document.

    Supported:
    - PDF
    - DOCX
    - TXT
    """

    if not file_bytes:
        raise ValueError(
            "The uploaded file is empty."
        )

    if not mime_type:
        raise ValueError(
            "File MIME type is missing."
        )

    # Normalize MIME type
    mime_type = mime_type.lower().strip()

    # -------------------------------------------------
    # PDF
    # -------------------------------------------------

    if mime_type == "application/pdf":
        text = extract_text_from_pdf(
            file_bytes
        )

    # -------------------------------------------------
    # DOCX
    # -------------------------------------------------

    elif mime_type == (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ):
        text = extract_text_from_docx(
            file_bytes
        )

    # -------------------------------------------------
    # TXT
    # -------------------------------------------------

    elif mime_type in (
        "text/plain",
        "text/txt"
    ):
        text = extract_text_from_txt(
            file_bytes
        )

    # -------------------------------------------------
    # Unsupported
    # -------------------------------------------------

    else:
        raise ValueError(
            f"Unsupported file type: {mime_type}"
        )

    # -------------------------------------------------
    # Make sure extraction produced text
    # -------------------------------------------------

    if not text:
        raise ValueError(
            "No readable text was found in the file."
        )

    return text