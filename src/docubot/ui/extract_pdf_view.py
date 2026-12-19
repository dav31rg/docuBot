"""Tkinter interface for extracting pages from a PDF."""

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from docubot.modules.extract_pdf_pages.exceptions import ExtractPdfPagesError
from docubot.modules.extract_pdf_pages.service import (
    extract_pdf_pages,
    get_pdf_page_count,
    parse_page_ranges,
)


class ExtractPdfView(ttk.Frame):
    """Widgets and event handlers for extracting PDF pages."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=16)
        self._input_path: Path | None = None
        self._page_count = 0
        self._output_path = tk.StringVar()
        self._range_expression = tk.StringVar()
        self._document_info = tk.StringVar(value="No PDF selected")
        self._selection_count = tk.StringVar(value="0 pages selected")
        self._build_widgets()

    def _build_widgets(self) -> None:
        self.columnconfigure(0, weight=1)
        ttk.Button(self, text="Choose PDF…", command=self._choose_input).grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(self, textvariable=self._document_info).grid(
            row=1, column=0, sticky="w", pady=(8, 12)
        )

        ttk.Label(self, text="Select pages (page numbers start at 1)").grid(
            row=2, column=0, sticky="w", pady=(0, 6)
        )
        list_frame = ttk.Frame(self)
        list_frame.grid(row=3, column=0, sticky="nsew")
        self.rowconfigure(3, weight=1)
        list_frame.columnconfigure(0, weight=1)
        self._page_list = tk.Listbox(
            list_frame, height=12, selectmode=tk.EXTENDED, exportselection=False
        )
        self._page_list.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            list_frame, orient=tk.VERTICAL, command=self._page_list.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self._page_list.configure(yscrollcommand=scrollbar.set)
        self._page_list.bind("<<ListboxSelect>>", self._update_selection_count)

        range_row = ttk.Frame(self)
        range_row.grid(row=4, column=0, sticky="ew", pady=(10, 4))
        ttk.Label(range_row, text="Page ranges").pack(side=tk.LEFT, padx=(0, 8))
        ttk.Entry(range_row, textvariable=self._range_expression).pack(
            side=tk.LEFT, fill=tk.X, expand=True
        )
        ttk.Button(range_row, text="Apply", command=self._apply_page_ranges).pack(
            side=tk.LEFT, padx=(8, 0)
        )
        ttk.Label(self, textvariable=self._selection_count).grid(
            row=5, column=0, sticky="w", pady=(2, 10)
        )

        ttk.Label(self, text="Save extracted PDF as").grid(
            row=6, column=0, sticky="w", pady=(0, 4)
        )
        output_row = ttk.Frame(self)
        output_row.grid(row=7, column=0, sticky="ew")
        output_row.columnconfigure(0, weight=1)
        ttk.Entry(output_row, textvariable=self._output_path).grid(
            row=0, column=0, sticky="ew"
        )
        ttk.Button(output_row, text="Browse…", command=self._choose_output).grid(
            row=0, column=1, padx=(8, 0)
        )
        ttk.Button(self, text="Extract pages", command=self._extract).grid(
            row=8, column=0, sticky="e", pady=(14, 0)
        )

    def _choose_input(self) -> None:
        selected = filedialog.askopenfilename(
            title="Select a PDF",
            filetypes=(("PDF files", ("*.pdf", "*.PDF")),),
        )
        if not selected:
            return
        path = Path(selected)
        try:
            page_count = get_pdf_page_count(path)
        except ExtractPdfPagesError as exc:
            self._clear_document()
            messagebox.showerror("Could not read PDF", str(exc))
            return

        self._input_path = path
        self._page_count = page_count
        self._document_info.set(f"{path.name} — {page_count} pages")
        self._page_list.delete(0, tk.END)
        for page_number in range(1, page_count + 1):
            self._page_list.insert(tk.END, f"Page {page_number}")
        self._range_expression.set("")
        self._update_selection_count()
        self._output_path.set(str(path.with_name(f"{path.stem}_extracted.pdf")))

    def _clear_document(self) -> None:
        self._input_path = None
        self._page_count = 0
        self._document_info.set("No PDF selected")
        self._page_list.delete(0, tk.END)
        self._update_selection_count()

    def _selected_page_numbers(self) -> list[int]:
        return [index + 1 for index in self._page_list.curselection()]

    def _update_selection_count(self, _event: tk.Event | None = None) -> None:
        count = len(self._selected_page_numbers())
        label = "page" if count == 1 else "pages"
        self._selection_count.set(f"{count} {label} selected")

    def _apply_page_ranges(self) -> None:
        if self._input_path is None:
            messagebox.showerror("No PDF selected", "Choose a PDF first.")
            return
        try:
            page_numbers = parse_page_ranges(
                self._range_expression.get(), self._page_count
            )
        except ExtractPdfPagesError as exc:
            messagebox.showerror("Invalid page range", str(exc))
            return
        self._page_list.selection_clear(0, tk.END)
        for page_number in page_numbers:
            self._page_list.selection_set(page_number - 1)
        self._update_selection_count()

    def _choose_output(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Save extracted PDF",
            defaultextension=".pdf",
            filetypes=(("PDF files", ("*.pdf", "*.PDF")),),
        )
        if path:
            self._output_path.set(path)

    def _extract(self) -> None:
        if self._input_path is None:
            messagebox.showerror("No PDF selected", "Choose a PDF first.")
            return
        output = self._output_path.get().strip()
        if not output:
            messagebox.showerror(
                "Output required", "Choose where to save the extracted PDF."
            )
            return
        try:
            result = extract_pdf_pages(
                self._input_path, self._selected_page_numbers(), output
            )
        except ExtractPdfPagesError as exc:
            messagebox.showerror("Could not extract pages", str(exc))
            return
        messagebox.showinfo("Pages extracted", f"PDF saved to:\n{result}")
