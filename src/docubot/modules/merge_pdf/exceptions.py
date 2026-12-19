"""Errors raised by the PDF merge feature."""


class MergePdfError(Exception):
    """Base class for errors that can be shown to a user."""


class InsufficientInputFilesError(MergePdfError):
    """Raised when fewer than two input files are provided."""


class InvalidInputFileError(MergePdfError):
    """Raised when an input path is missing or is not a readable PDF."""


class CorruptedPdfError(InvalidInputFileError):
    """Raised when a PDF cannot be parsed or merged."""


class PasswordProtectedPdfError(MergePdfError):
    """Raised when an encrypted PDF cannot be opened without a password."""


class InvalidOutputPathError(MergePdfError):
    """Raised when the output location cannot be used."""


class OutputOverwritesInputError(InvalidOutputPathError):
    """Raised when the output path refers to one of the input files."""
