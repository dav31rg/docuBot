"""Errors raised by the PDF page extraction feature."""


class ExtractPdfPagesError(Exception):
    """Base class for extraction errors that can be shown to a user."""


class InvalidInputPdfError(ExtractPdfPagesError):
    """Raised when the input path is missing or cannot be read."""


class CorruptedPdfError(InvalidInputPdfError):
    """Raised when the input PDF cannot be parsed."""


class PasswordProtectedPdfError(ExtractPdfPagesError):
    """Raised when an encrypted PDF requires a password."""


class InvalidPageSelectionError(ExtractPdfPagesError):
    """Raised when selected page numbers are empty or out of range."""


class InvalidOutputPathError(ExtractPdfPagesError):
    """Raised when the output path cannot be used."""


class OutputOverwritesInputError(InvalidOutputPathError):
    """Raised when output would replace the input document."""


class ExtractionError(ExtractPdfPagesError):
    """Raised when selected pages cannot be written to the output PDF."""
