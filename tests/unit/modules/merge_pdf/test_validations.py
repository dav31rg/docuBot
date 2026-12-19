"""Tests for PDF merge validation and error handling."""

from pathlib import Path

import pytest
from pypdf import PdfWriter

from docubot.modules.merge_pdf.exceptions import (
    CorruptedPdfError,
    InsufficientInputFilesError,
    InvalidInputFileError,
    InvalidOutputPathError,
    OutputOverwritesInputError,
    PasswordProtectedPdfError,
)
from docubot.modules.merge_pdf.service import merge_pdfs


def _create_pdf(path: Path, *, password: str | None = None) -> None:
    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    if password:
        writer.encrypt(password)
    with path.open("wb") as output:
        writer.write(output)
    writer.close()


def test_requires_two_input_files(tmp_path: Path) -> None:
    with pytest.raises(InsufficientInputFilesError, match="at least two"):
        merge_pdfs([tmp_path / "one.pdf"], tmp_path / "out.pdf")


def test_missing_input_is_rejected(tmp_path: Path) -> None:
    valid = tmp_path / "valid.pdf"
    _create_pdf(valid)
    with pytest.raises(InvalidInputFileError, match="does not exist"):
        merge_pdfs([valid, tmp_path / "missing.pdf"], tmp_path / "out.pdf")


def test_corrupted_pdf_is_rejected(tmp_path: Path) -> None:
    valid = tmp_path / "valid.pdf"
    corrupt = tmp_path / "corrupt.pdf"
    _create_pdf(valid)
    corrupt.write_bytes(b"not a PDF")
    with pytest.raises(CorruptedPdfError, match="Could not read PDF"):
        merge_pdfs([valid, corrupt], tmp_path / "out.pdf")


def test_password_protected_pdf_is_rejected(tmp_path: Path) -> None:
    valid = tmp_path / "valid.pdf"
    protected = tmp_path / "protected.pdf"
    _create_pdf(valid)
    _create_pdf(protected, password="secret")
    with pytest.raises(PasswordProtectedPdfError, match="password-protected"):
        merge_pdfs([valid, protected], tmp_path / "out.pdf")


def test_missing_output_directory_is_rejected(tmp_path: Path) -> None:
    first = tmp_path / "first.pdf"
    second = tmp_path / "second.pdf"
    _create_pdf(first)
    _create_pdf(second)
    with pytest.raises(InvalidOutputPathError, match="directory does not exist"):
        merge_pdfs([first, second], tmp_path / "missing" / "out.pdf")


def test_output_cannot_overwrite_input(tmp_path: Path) -> None:
    first = tmp_path / "first.pdf"
    second = tmp_path / "second.pdf"
    _create_pdf(first)
    _create_pdf(second)
    with pytest.raises(OutputOverwritesInputError, match="cannot be one"):
        merge_pdfs([first, second], first)


def test_existing_output_is_preserved_if_merge_fails(tmp_path: Path) -> None:
    valid = tmp_path / "valid.pdf"
    corrupt = tmp_path / "corrupt.pdf"
    output = tmp_path / "out.pdf"
    _create_pdf(valid)
    corrupt.write_bytes(b"broken")
    output.write_bytes(b"existing output")

    with pytest.raises(CorruptedPdfError):
        merge_pdfs([valid, corrupt], output)

    assert output.read_bytes() == b"existing output"
