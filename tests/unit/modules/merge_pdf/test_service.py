"""Tests for merging valid PDF files."""

from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter

from docubot.modules.merge_pdf.exceptions import CorruptedPdfError
from docubot.modules.merge_pdf.service import merge_pdfs


def _create_pdf(path: Path, page_text: str) -> None:
    writer = PdfWriter()
    width = 72 if page_text == "first" else 144
    writer.add_blank_page(width=width, height=72)
    writer.add_metadata({"/Title": page_text})
    with path.open("wb") as output:
        writer.write(output)
    writer.close()


def test_merge_pdfs_creates_output(tmp_path: Path) -> None:
    first = tmp_path / "first.pdf"
    second = tmp_path / "second.pdf"
    output = tmp_path / "merged.pdf"
    _create_pdf(first, "first")
    _create_pdf(second, "second")

    result = merge_pdfs([first, second], output)

    assert result == output
    assert output.is_file()
    assert len(PdfReader(output).pages) == 2


def test_merge_pdfs_preserves_input_order(tmp_path: Path) -> None:
    first = tmp_path / "first.pdf"
    second = tmp_path / "second.pdf"
    output = tmp_path / "merged.pdf"
    _create_pdf(first, "first")
    _create_pdf(second, "second")

    merge_pdfs([second, first], output)

    reader = PdfReader(output)
    assert [float(page.mediabox.width) for page in reader.pages] == [144, 72]


def test_cleanup_temp_file_when_write_fails(tmp_path: Path, monkeypatch) -> None:
    first = tmp_path / "first.pdf"
    second = tmp_path / "second.pdf"
    _create_pdf(first, "first")
    _create_pdf(second, "second")

    def fail_write(self, stream) -> None:
        stream.write(b"incomplete")
        raise OSError("simulated write failure")

    monkeypatch.setattr(PdfWriter, "write", fail_write)
    with pytest.raises(CorruptedPdfError, match="complete the PDF merge"):
        merge_pdfs([first, second], tmp_path / "merged.pdf")

    assert not (tmp_path / "merged.pdf").exists()
    assert list(tmp_path.glob(".docubot-*.pdf")) == []
