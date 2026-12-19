"""PDF page extraction operations, independent of Tkinter."""

import os
import re
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import BinaryIO

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError

from docubot.modules.extract_pdf_pages.exceptions import (
    CorruptedPdfError,
    ExtractionError,
    InvalidInputPdfError,
    InvalidOutputPathError,
    InvalidPageSelectionError,
    OutputOverwritesInputError,
    PasswordProtectedPdfError,
)

_PAGE_RANGE_PATTERN = re.compile(r"(\d+)(?:\s*-\s*(\d+))?")


def parse_page_ranges(expression: str, page_count: int) -> list[int]:
    """Parse a comma-separated page expression into sorted 1-based pages."""
    if not expression.strip():
        raise InvalidPageSelectionError("Enter at least one page number.")

    selected_pages: set[int] = set()
    for item in expression.split(","):
        match = _PAGE_RANGE_PATTERN.fullmatch(item.strip())
        if match is None:
            raise InvalidPageSelectionError(
                f"Invalid page range: {item.strip() or expression}"
            )
        start = int(match.group(1))
        end = int(match.group(2) or start)
        if start < 1 or end < 1 or end < start:
            raise InvalidPageSelectionError(f"Invalid page range: {item.strip()}")
        if end > page_count:
            raise InvalidPageSelectionError(
                f"Page numbers must be between 1 and {page_count}."
            )
        selected_pages.update(range(start, end + 1))

    return sorted(selected_pages)


def _validate_input_path(input_pdf: Path) -> None:
    if not input_pdf.is_file():
        raise InvalidInputPdfError(f"Input PDF does not exist: {input_pdf}")
    if not os.access(input_pdf, os.R_OK):
        raise InvalidInputPdfError(f"Input PDF is not readable: {input_pdf}")


def _open_reader(input_pdf: Path) -> tuple[BinaryIO, PdfReader]:
    """Open and validate a PDF, returning its stream and reader."""
    _validate_input_path(input_pdf)
    stream: BinaryIO | None = None
    try:
        stream = input_pdf.open("rb")
        reader = PdfReader(stream, strict=True)
        if reader.is_encrypted:
            try:
                decrypted = reader.decrypt("")
            except (PdfReadError, ValueError):
                decrypted = 0
            if not decrypted:
                raise PasswordProtectedPdfError(
                    f"PDF is password-protected: {input_pdf}"
                )
        return stream, reader
    except PasswordProtectedPdfError:
        if stream is not None:
            stream.close()
        raise
    except OSError as exc:
        if stream is not None:
            stream.close()
        raise InvalidInputPdfError(f"Could not open input PDF: {input_pdf}") from exc
    except (PdfReadError, ValueError, KeyError) as exc:
        if stream is not None:
            stream.close()
        raise CorruptedPdfError(f"Could not read PDF: {input_pdf}") from exc


def get_pdf_page_count(input_path: str | Path) -> int:
    """Return the page count for a readable, unencrypted PDF."""
    input_pdf = Path(input_path).expanduser()
    stream, reader = _open_reader(input_pdf)
    try:
        return len(reader.pages)
    except (PdfReadError, ValueError, KeyError) as exc:
        raise CorruptedPdfError(f"Could not read PDF: {input_pdf}") from exc
    finally:
        stream.close()


def _validated_page_numbers(page_numbers: Sequence[int], page_count: int) -> list[int]:
    if not page_numbers:
        raise InvalidPageSelectionError("Select at least one page to extract.")
    if any(
        not isinstance(page, int) or isinstance(page, bool) for page in page_numbers
    ):
        raise InvalidPageSelectionError("Page numbers must be whole numbers.")
    if any(page < 1 or page > page_count for page in page_numbers):
        raise InvalidPageSelectionError(
            f"Page numbers must be between 1 and {page_count}."
        )
    return sorted(set(page_numbers))


def _validate_output_path(input_pdf: Path, output_pdf: Path) -> Path:
    try:
        if input_pdf.resolve() == output_pdf.resolve():
            raise OutputOverwritesInputError("The output file cannot be the input PDF.")
    except (OSError, RuntimeError) as exc:
        raise InvalidOutputPathError(f"Invalid output path: {output_pdf}") from exc

    if not output_pdf.parent.is_dir():
        raise InvalidOutputPathError(
            f"Output directory does not exist: {output_pdf.parent}"
        )
    if output_pdf.exists() and not output_pdf.is_file():
        raise InvalidOutputPathError(f"Output path is not a file: {output_pdf}")
    return output_pdf


def extract_pdf_pages(
    input_path: str | Path,
    page_numbers: Sequence[int],
    output_path: str | Path,
) -> Path:
    """Extract selected 1-based pages in document order into a new PDF."""
    input_pdf = Path(input_path).expanduser()
    output_pdf = _validate_output_path(input_pdf, Path(output_path).expanduser())
    stream, reader = _open_reader(input_pdf)
    temporary_path: Path | None = None
    writer = PdfWriter()
    try:
        try:
            page_count = len(reader.pages)
            selected_pages = _validated_page_numbers(page_numbers, page_count)
            for page_number in selected_pages:
                writer.add_page(reader.pages[page_number - 1])

            with tempfile.NamedTemporaryFile(
                mode="wb",
                suffix=".pdf",
                prefix=".docubot-",
                dir=output_pdf.parent,
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                writer.write(temporary_file)
        except (PdfReadError, ValueError, KeyError, IndexError) as exc:
            raise CorruptedPdfError(
                f"Could not extract pages from PDF: {input_pdf}"
            ) from exc
        except OSError as exc:
            raise ExtractionError("Could not write the extracted PDF.") from exc

        try:
            os.replace(temporary_path, output_pdf)
        except OSError as exc:
            raise ExtractionError(
                f"Could not save the extracted PDF: {output_pdf}"
            ) from exc
        temporary_path = None
    finally:
        try:
            writer.close()
        finally:
            try:
                stream.close()
            finally:
                if temporary_path is not None:
                    temporary_path.unlink(missing_ok=True)

    return output_pdf
