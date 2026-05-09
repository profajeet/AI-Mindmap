from backend.models.schemas import ParsedContent
from backend.services.parsers import xlsx_parser, docx_parser, pdf_parser, text_parser
from backend.settings import settings


class UnsupportedFileTypeError(ValueError):
    pass


class EmptyContentError(ValueError):
    pass


def extract_content(
    file_bytes: bytes | None,
    filename: str | None,
    text_input: str | None,
) -> ParsedContent:
    if text_input is not None:
        raw = text_parser.parse(text_input, "text_input", max_chars=settings.MAX_TEXT_CHARS)
    elif file_bytes is not None and filename is not None:
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if ext in ("xlsx", "xls", "csv"):
            raw = xlsx_parser.parse(file_bytes, filename)
        elif ext in ("docx", "doc"):
            raw = docx_parser.parse(file_bytes, filename)
        elif ext == "pdf":
            raw = pdf_parser.parse(file_bytes, filename)
        else:
            raise UnsupportedFileTypeError(f"Unsupported type: .{ext}. Use xlsx/docx/pdf.")
    else:
        raise ValueError("No input provided.")

    if not raw.get("sections"):
        raise EmptyContentError("No content found in input.")

    return ParsedContent(**raw)
