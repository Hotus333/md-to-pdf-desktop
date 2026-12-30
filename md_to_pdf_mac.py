#!/usr/bin/env python3
"""
Convertisseur Markdown → PDF (Desktop) - Version Mac simple
Sans dépendance système lourde.
"""

import os
import sys
import threading
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
import markdown
from xhtml2pdf import pisa

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    DND_AVAILABLE = True
except ImportError:
    DND_AVAILABLE = False

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class MdToPdfApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Convertisseur Markdown → PDF")
        self.geometry("720x620")
        self.minsize(640, 560)

        self.selected_files = []
        self.output_dir = None
        self.is_converting = False

        self.create_widgets()
        self.setup_drag_and_drop()

    def create_widgets(self):
        title = ctk.CTkLabel(self, text="Convertisseur Markdown → PDF", font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(pady=(18, 6))

        subtitle = ctk.CTkLabel(self, text="Glissez-déposez vos fichiers .md", font=ctk.CTkFont(size=13), text_color="gray70")
        subtitle.pack(pady=(0, 12))

        self.drop_frame = ctk.CTkFrame(self, height=90, corner_radius=12, border_width=2, border_color="#3a3a3a")
        self.drop_frame.pack(pady=8, padx=40, fill="x")
        self.drop_frame.pack_propagate(False)

        self.drop_label = ctk.CTkLabel(self.drop_frame, text="Déposez vos fichiers .md ici", font=ctk.CTkFont(size=15), text_color="gray60")
        self.drop_label.pack(expand=True)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=8, padx=40, fill="x")

        self.btn_select = ctk.CTkButton(btn_frame, text="Sélectionner les fichiers .md", command=self.select_files, height=38)
        self.btn_select.pack(side="left", expand=True, padx=(0, 8))

        self.btn_output = ctk.CTkButton(btn_frame, text="Dossier de sortie", command=self.select_output_dir, height=38, fg_color="#4a4a4a", hover_color="#5a5a5a")
        self.btn_output.pack(side="left", expand=True)

        self.lbl_files = ctk.CTkLabel(self, text="Aucun fichier sélectionné", font=ctk.CTkFont(size=12), wraplength=640)
        self.lbl_files.pack(pady=6)

        self.lbl_output = ctk.CTkLabel(self, text="Dossier de sortie : même dossier que les sources", font=ctk.CTkFont(size=12), text_color="gray60")
        self.lbl_output.pack(pady=(0, 8))

        self.progress = ctk.CTkProgressBar(self)
        self.progress.pack(pady=6, padx=40, fill="x")
        self.progress.set(0)

        self.lbl_progress = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12))
        self.lbl_progress.pack(pady=(0, 6))

        self.log_box = ctk.CTkTextbox(self, height=160, font=ctk.CTkFont(size=12))
        self.log_box.pack(pady=8, padx=40, fill="both", expand=True)
        self.log("Prêt. Glissez-déposez des fichiers .md.")

        self.btn_convert = ctk.CTkButton(self, text="Convertir en PDF", command=self.start_conversion, height=44, font=ctk.CTkFont(size=16, weight="bold"))
        self.btn_convert.pack(pady=(10, 18), padx=40, fill="x")

    def setup_drag_and_drop(self):
        if not DND_AVAILABLE:
            self.drop_label.configure(text="Glisser-déposer non disponible")
            return
        try:
            self.TkdndVersion = TkinterDnD._require(self)
            self.drop_frame.drop_target_register(DND_FILES)
            self.drop_frame.dnd_bind("<<Drop>>", self.on_drop)
            self.drop_frame.dnd_bind("<<DragEnter>>", self.on_drag_enter)
            self.drop_frame.dnd_bind("<<DragLeave>>", self.on_drag_leave)
        except Exception as e:
            self.log(f"DnD non activé : {e}")

    def on_drag_enter(self, event):
        self.drop_frame.configure(border_color="#1f6aa5")
        self.drop_label.configure(text="Relâchez pour ajouter", text_color="#1f6aa5")

    def on_drag_leave(self, event):
        self.drop_frame.configure(border_color="#3a3a3a")
        self.drop_label.configure(text="Déposez vos fichiers .md ici", text_color="gray60")

    def on_drop(self, event):
        self.on_drag_leave(None)
        files = self.parse_drop_paths(event.data)
        md_files = [f for f in files if f.lower().endswith((".md", ".markdown"))]
        for f in md_files:
            if f not in self.selected_files:
                self.selected_files.append(f)
        self.update_files_label()
        if md_files:
            self.log(f"{len(md_files)} fichier(s) ajouté(s).")

    def parse_drop_paths(self, data: str) -> list:
        files = []
        if not data:
            return files
        current = ""
        in_brace = False
        for char in data:
            if char == "{":
                in_brace = True
                current = ""
            elif char == "}":
                in_brace = False
                if current:
                    files.append(current)
                current = ""
            elif char == " " and not in_brace:
                if current:
                    files.append(current)
                current = ""
            else:
                current += char
        if current:
            files.append(current)
        return [f.strip() for f in files if f.strip()]

    def update_files_label(self):
        count = len(self.selected_files)
        if count == 0:
            self.lbl_files.configure(text="Aucun fichier sélectionné")
            return
        names = ", ".join(Path(f).name for f in self.selected_files[:3])
        if count > 3:
            names += f" ... (+{count-3})"
        self.lbl_files.configure(text=f"{count} fichier(s) : {names}")

    def log(self, message: str):
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.update_idletasks()

    def select_files(self):
        files = filedialog.askopenfilenames(filetypes=[("Markdown", "*.md *.markdown")])
        for f in files:
            if f not in self.selected_files:
                self.selected_files.append(f)
        self.update_files_label()

    def select_output_dir(self):
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir = directory
            self.lbl_output.configure(text=f"Dossier de sortie : {directory}")

    def convert_file(self, md_path: str, output_path: str) -> bool:
        try:
            with open(md_path, "r", encoding="utf-8") as f:
                md_content = f.read()

            html_content = markdown.markdown(md_content, extensions=["extra", "codehilite", "nl2br"])

            full_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <style>
                    body {{ font-family: Helvetica, Arial, sans-serif; font-size: 11pt; line-height: 1.5; }}
                    h1 {{ font-size: 20pt; border-bottom: 2px solid #1f6aa5; }}
                    h2 {{ font-size: 16pt; border-bottom: 1px solid #ddd; }}
                    code {{ background: #f4f4f4; padding: 2px 4px; }}
                    pre {{ background: #f8f8f8; padding: 10px; }}
                    table {{ border-collapse: collapse; width: 100%; }}
                    th, td {{ border: 1px solid #ddd; padding: 6px; }}
                    th {{ background: #f0f0f0; }}
                </style>
            </head>
            <body>{html_content}</body>
            </html>
            """

            with open(output_path, "wb") as pdf_file:
                pisa_status = pisa.CreatePDF(full_html, dest=pdf_file)
            return not pisa_status.err
        except Exception as e:
            self.log(f"  Erreur : {e}")
            return False

    def conversion_thread(self):
        total = len(self.selected_files)
        success = failed = 0
        for i, md_path in enumerate(self.selected_files):
            filename = Path(md_path).name
            self.lbl_progress.configure(text=f"{filename} ({i+1}/{total})")
            self.progress.set(i / total)
            self.log(f"→ {filename}")

            out_dir = Path(self.output_dir) if self.output_dir else Path(md_path).parent
            out_dir.mkdir(parents=True, exist_ok=True)
            pdf_path = out_dir / f"{Path(md_path).stem}.pdf"

            if self.convert_file(md_path, str(pdf_path)):
                self.log(f"  ✓ {pdf_path.name}")
                success += 1
            else:
                self.log(f"  ✗ Échec")
                failed += 1
            self.progress.set((i + 1) / total)

        self.btn_convert.configure(state="normal", text="Convertir en PDF")
        self.lbl_progress.configure(text="Terminé")
        messagebox.showinfo("Terminé", f"{success} réussi(s), {failed} échec(s)")

    def start_conversion(self):
        if not self.selected_files:
            messagebox.showwarning("Aucun fichier", "Sélectionnez ou déposez des fichiers .md")
            return
        self.btn_convert.configure(state="disabled", text="Conversion...")
        self.progress.set(0)
        self.log_box.delete("1.0", "end")
        threading.Thread(target=self.conversion_thread, daemon=True).start()


def main():
    app = MdToPdfApp()
    app.mainloop()


if __name__ == "__main__":
    main()
