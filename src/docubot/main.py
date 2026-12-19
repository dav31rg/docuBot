"""Application entry point."""

import tkinter as tk

from docubot.ui.merge_pdf_view import MergePdfView


def main() -> None:
    """Start the DocuBot desktop application."""
    root = tk.Tk()
    root.title("DocuBot — Merge PDFs")
    root.minsize(620, 400)
    MergePdfView(root).pack(fill=tk.BOTH, expand=True)
    root.mainloop()


if __name__ == "__main__":
    main()
