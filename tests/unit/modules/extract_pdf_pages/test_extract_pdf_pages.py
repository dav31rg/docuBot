"""Tests for PDF page extraction and range validation."""

from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter

from docubot.modules.extract_pdf_pages.exceptions import (
    CorruptedPdfError,
    ExtractionError,
    InvalidInputPdfError,
    InvalidOutputPathError,
    InvalidPageSelectionError,
    OutputOverwritesInputError,
    PasswordProtectedPdfError,
)
from docubot.modules.extract_pdf_pages.service import (
    extract_pdf_pages,
    get_pdf_page_count,
    parse_page_ranges,
)


def _create_pdf(
    path: Path, page_widths: list[int], password: str | None = None
) -> None:
    writer = PdfWriter()
    for width in page_widths:
        writer.add_blank_page(width=width, height=72)
    if password:
        writer.encrypt(password)
    with path.open("wb") as output:
        writer.write(output)
    writer.close()


def test_extract_one_page(tmp_path: Path) -> None:
    source = tmp_path / "source.pdf"
    output = tmp_path / "one-page.pdf"
    _create_pdf(source, [72, 144, 216])

    result = extract_pdf_pages(source, [2], output)

    reader = PdfReader(result)
    assert len(reader.pages) == 1
    assert float(reader.pages[0].mediabox.width) == 144


def test_extract_multiple_pages_in_document_order(tmp_path: Path) -> None:
    source = tmp_path / "source.pdf"
    output = tmp_path / "selected.pdf"
    _create_pdf(source, [72, 108, 144, 180])

    extract_pdf_pages(source, [4, 2], output)

    reader = PdfReader(output)
    assert [float(page.mediabox.width) for page in reader.pages] == [108, 180]


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("1,3,5", [1, 3, 5]),
        ("1-5", [1, 2, 3, 4, 5]),
        ("1,3,5-8,12", [1, 3, 5, 6, 7, 8, 12]),
        ("5, 1-3, 3", [1, 2, 3, 5]),
    ],
)
def test_parse_page_ranges(expression: str, expected: list[int]) -> None:
    assert parse_page_ranges(expression, 12) == expected


@pytest.mark.parametrize("expression", ["", "1,,2", "0", "4-2", "1-8"])
def test_parse_invalid_page_ranges(expression: str) -> None:
    with pytest.raises(InvalidPageSelectionError):
        parse_page_ranges(expression, 5)


def test_rejects_empty_page_selection(tmp_path: Path) -> None:
    source = tmp_path / "source.pdf"
    _create_pdf(source, [72])
    with pytest.raises(InvalidPageSelectionError, match="at least one"):
        extract_pdf_pages(source, [], tmp_path / "out.pdf")


@pytest.mark.parametrize("page_numbers", [[0], [3], [-1], [1, 3]])
def test_rejects_page_numbers_outside_document(
    tmp_path: Path, page_numbers: list[int]
) -> None:
    source = tmp_path / "source.pdf"
    _create_pdf(source, [72, 144])
    with pytest.raises(InvalidPageSelectionError, match="between 1 and 2"):
        extract_pdf_pages(source, page_numbers, tmp_path / "out.pdf")


def test_missing_input_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(InvalidInputPdfError, match="does not exist"):
        get_pdf_page_count(tmp_path / "missing.pdf")


def test_corrupted_pdf_is_rejected(tmp_path: Path) -> None:
    source = tmp_path / "broken.pdf"
    source.write_bytes(b"not a pdf")
    with pytest.raises(CorruptedPdfError):
        get_pdf_page_count(source)


def test_password_protected_pdf_is_rejected(tmp_path: Path) -> None:
    source = tmp_path / "protected.pdf"
    _create_pdf(source, [72], password="secret")
    with pytest.raises(PasswordProtectedPdfError, match="password-protected"):
        get_pdf_page_count(source)


def test_missing_output_directory_is_rejected(tmp_path: Path) -> None:
    source = tmp_path / "source.pdf"
    _create_pdf(source, [72])
    with pytest.raises(InvalidOutputPathError, match="directory does not exist"):
        extract_pdf_pages(source, [1], tmp_path / "missing" / "out.pdf")


def test_output_cannot_overwrite_input(tmp_path: Path) -> None:
    source = tmp_path / "source.pdf"
    _create_pdf(source, [72])
    with pytest.raises(OutputOverwritesInputError, match="cannot be the input"):
        extract_pdf_pages(source, [1], source)


def test_cleanup_after_extraction_failure(tmp_path: Path, monkeypatch) -> None:
    source = tmp_path / "source.pdf"
    _create_pdf(source, [72, 144])

    def fail_write(self, stream) -> None:
        stream.write(b"incomplete")
        raise OSError("simulated write failure")

    monkeypatch.setattr(PdfWriter, "write", fail_write)
    with pytest.raises(ExtractionError, match="write the extracted PDF"):
        extract_pdf_pages(source, [1], tmp_path / "out.pdf")

    assert not (tmp_path / "out.pdf").exists()
    assert list(tmp_path.glob(".docubot-*.pdf")) == []
