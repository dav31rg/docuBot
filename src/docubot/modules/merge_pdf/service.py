"""PDF merge operation, independent of the graphical interface."""

import os
import tempfile
from collections.abc import Sequence
from contextlib import ExitStack
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError

from docubot.modules.merge_pdf.exceptions import (
    CorruptedPdfError,
    InsufficientInputFilesError,
    InvalidInputFileError,
    InvalidOutputPathError,
    OutputOverwritesInputError,
    PasswordProtectedPdfError,
)


def merge_pdfs(input_paths: Sequence[str | Path], output_path: str | Path) -> Path:
    """Merge PDFs in caller-provided order and return the output path."""
    if len(input_paths) < 2:
        raise InsufficientInputFilesError("Select at least two PDF files to merge.")

    inputs = [Path(path).expanduser() for path in input_paths]
    output = Path(output_path).expanduser()

    try:
        output_resolved = output.resolve()
        for input_path in inputs:
            if input_path.resolve() == output_resolved:
                raise OutputOverwritesInputError(
                    "The output file cannot be one of the input PDFs."
                )
    except (OSError, RuntimeError) as exc:
        raise InvalidOutputPathError(f"Invalid output path: {output}") from exc

    for input_path in inputs:
        if not input_path.is_file():
            raise InvalidInputFileError(f"Input file does not exist: {input_path}")
        if not os.access(input_path, os.R_OK):
            raise InvalidInputFileError(f"Input file is not readable: {input_path}")

    parent = output.parent
    if not parent.is_dir():
        raise InvalidOutputPathError(f"Output directory does not exist: {parent}")
    if output.exists() and not output.is_file():
        raise InvalidOutputPathError(f"Output path is not a file: {output}")

    temporary_path: Path | None = None
    try:
        writer = PdfWriter()
        try:
            with ExitStack() as stack:
                for input_path in inputs:
                    try:
                        source = stack.enter_context(input_path.open("rb"))
                        reader = PdfReader(source, strict=True)
                        if reader.is_encrypted:
                            try:
                                decrypted = reader.decrypt("")
                            except (PdfReadError, ValueError):
                                decrypted = 0
                            if not decrypted:
                                raise PasswordProtectedPdfError(
                                    f"PDF is password-protected: {input_path}"
                                )
                        writer.append(reader)
                    except PasswordProtectedPdfError:
                        raise
                    except (OSError, PdfReadError, ValueError, KeyError) as exc:
                        raise CorruptedPdfError(
                            f"Could not read PDF: {input_path}"
                        ) from exc

                with tempfile.NamedTemporaryFile(
                    mode="wb",
                    suffix=".pdf",
                    prefix=".docubot-",
                    dir=parent,
                    delete=False,
                ) as temporary_file:
                    temporary_path = Path(temporary_file.name)
                    writer.write(temporary_file)
        finally:
            writer.close()

        os.replace(temporary_path, output)
        temporary_path = None
    except (
        InsufficientInputFilesError,
        InvalidInputFileError,
        InvalidOutputPathError,
        PasswordProtectedPdfError,
    ):
        raise
    except (OSError, PdfReadError, ValueError, KeyError) as exc:
        raise CorruptedPdfError("Could not complete the PDF merge.") from exc
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    return output
