"""Tkinter interface for merging PDF files."""

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from docubot.modules.merge_pdf.exceptions import MergePdfError
from docubot.modules.merge_pdf.service import merge_pdfs


class MergePdfView(ttk.Frame):
    """Widgets and event handlers for the PDF merge screen."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=16)
        self._input_paths: list[Path] = []
        self._output_path = tk.StringVar()
        self._build_widgets()

    def _build_widgets(self) -> None:
        self.columnconfigure(0, weight=1)
        ttk.Label(self, text="PDF files to merge").grid(
            row=0, column=0, sticky="w", pady=(0, 8)
        )

        list_frame = ttk.Frame(self)
        list_frame.grid(row=1, column=0, sticky="nsew")
        self.rowconfigure(1, weight=1)
        list_frame.columnconfigure(0, weight=1)
        self._file_list = tk.Listbox(list_frame, height=10, selectmode=tk.SINGLE)
        self._file_list.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            list_frame, orient=tk.VERTICAL, command=self._file_list.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self._file_list.configure(yscrollcommand=scrollbar.set)

        actions = ttk.Frame(self)
        actions.grid(row=2, column=0, sticky="w", pady=8)
        ttk.Button(actions, text="Add PDFs…", command=self._add_files).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        ttk.Button(actions, text="Remove", command=self._remove_file).pack(
            side=tk.LEFT, padx=6
        )
        ttk.Button(actions, text="Move up", command=lambda: self._move_file(-1)).pack(
            side=tk.LEFT, padx=6
        )
        ttk.Button(actions, text="Move down", command=lambda: self._move_file(1)).pack(
            side=tk.LEFT, padx=6
        )

        ttk.Label(self, text="Save merged PDF as").grid(
            row=3, column=0, sticky="w", pady=(8, 4)
        )
        output_row = ttk.Frame(self)
        output_row.grid(row=4, column=0, sticky="ew")
        output_row.columnconfigure(0, weight=1)
        ttk.Entry(output_row, textvariable=self._output_path).grid(
            row=0, column=0, sticky="ew"
        )
        ttk.Button(output_row, text="Browse…", command=self._choose_output).grid(
            row=0, column=1, padx=(8, 0)
        )
        ttk.Button(self, text="Merge PDFs", command=self._merge).grid(
            row=5, column=0, sticky="e", pady=(14, 0)
        )

    def _refresh_list(self, selected_index: int | None = None) -> None:
        self._file_list.delete(0, tk.END)
        for path in self._input_paths:
            self._file_list.insert(tk.END, str(path))
        if selected_index is not None and self._input_paths:
            selected_index = min(selected_index, len(self._input_paths) - 1)
            self._file_list.selection_set(selected_index)
            self._file_list.activate(selected_index)

    def _add_files(self) -> None:
        paths = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=(("PDF files", ("*.pdf", "*.PDF")),),
        )
        for path in paths:
            candidate = Path(path)
            if candidate not in self._input_paths:
                self._input_paths.append(candidate)
        self._refresh_list()

    def _selected_index(self) -> int | None:
        selection = self._file_list.curselection()
        return int(selection[0]) if selection else None

    def _remove_file(self) -> None:
        index = self._selected_index()
        if index is not None:
            del self._input_paths[index]
            self._refresh_list(index)

    def _move_file(self, offset: int) -> None:
        index = self._selected_index()
        if index is None:
            return
        destination = index + offset
        if 0 <= destination < len(self._input_paths):
            self._input_paths[index], self._input_paths[destination] = (
                self._input_paths[destination],
                self._input_paths[index],
            )
            self._refresh_list(destination)

    def _choose_output(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Save merged PDF",
            defaultextension=".pdf",
            filetypes=(("PDF files", ("*.pdf", "*.PDF")),),
        )
        if path:
            self._output_path.set(path)

    def _merge(self) -> None:
        output = self._output_path.get().strip()
        if not output:
            messagebox.showerror(
                "Output required", "Choose where to save the merged PDF."
            )
            return
        try:
            result = merge_pdfs(self._input_paths, output)
        except MergePdfError as exc:
            messagebox.showerror("Could not merge PDFs", str(exc))
            return
        messagebox.showinfo("PDFs merged", f"Merged PDF saved to:\n{result}")
