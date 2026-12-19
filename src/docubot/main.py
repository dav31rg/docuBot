"""Application entry point."""

import tkinter as tk
from tkinter import ttk

from docubot.ui.extract_pdf_view import ExtractPdfView
from docubot.ui.merge_pdf_view import MergePdfView


def main() -> None:
    """Start the DocuBot desktop application."""
    root = tk.Tk()
    root.title("DocuBot")
    root.minsize(700, 540)
    tools = ttk.Notebook(root)
    tools.pack(fill=tk.BOTH, expand=True)
    tools.add(MergePdfView(tools), text="Merge PDF")
    tools.add(ExtractPdfView(tools), text="Extract PDF Pages")
    root.mainloop()


if __name__ == "__main__":
    main()
