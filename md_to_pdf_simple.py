#!/usr/bin/env python3
"""
Convertisseur Markdown → PDF - Version ultra-compatible Mac
Interface tkinter standard (pas de CustomTkinter).
"""

import threading
from pathlib import Path
from tkinter import Tk, Frame, Label, Button, Text, Scrollbar, filedialog, messagebox, ttk

import markdown
from xhtml2pdf import pisa

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    DND_AVAILABLE = True
except ImportError:
    DND_AVAILABLE = False


class MdToPdfApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Convertisseur Markdown → PDF")
        self.root.geometry("700x580")
        self.root.configure(bg="#2b2b2b")

        self.selected_files = []
        self.output_dir = None

        self.create_widgets()
        if DND_AVAILABLE:
            self.setup_dnd()

    def create_widgets(self):
        # Titre
        Label(self.root, text="Convertisseur Markdown → PDF", font=("Helvetica", 18, "bold"),
              bg="#2b2b2b", fg="white").pack(pady=(15, 5))

        Label(self.root, text="Glissez-déposez vos fichiers .md", font=("Helvetica", 11),
              bg="#2b2b2b", fg="#aaaaaa").pack(pady=(0, 10))

        # Zone drop
        self.drop_frame = Frame(self.root, bg="#3a3a3a", height=80, highlightbackground="#555", highlightthickness=1)
        self.drop_frame.pack(fill="x", padx=40, pady=5)
        self.drop_frame.pack_propagate(False)
        self.drop_label = Label(self.drop_frame, text="Déposez vos fichiers .md ici",
                                 bg="#3a3a3a", fg="#aaaaaa", font=("Helvetica", 13))
        self.drop_label.pack(expand=True)

        # Boutons
        btn_frame = Frame(self.root, bg="#2b2b2b")
        btn_frame.pack(fill="x", padx=40, pady=8)

        Button(btn_frame, text="Sélectionner les fichiers .md", command=self.select_files,
               bg="#1f6aa5", fg="white", relief="flat", padx=10, pady=6).pack(side="left", expand=True, padx=(0, 5))
        Button(btn_frame, text="Dossier de sortie", command=self.select_output,
               bg="#4a4a4a", fg="white", relief="flat", padx=10, pady=6).pack(side="left", expand=True)

        self.lbl_files = Label(self.root, text="Aucun fichier sélectionné", bg="#2b2b2b", fg="#cccccc")
        self.lbl_files.pack(pady=4)

        self.lbl_output = Label(self.root, text="Sortie : même dossier que les sources", bg="#2b2b2b", fg="#888888")
        self.lbl_output.pack(pady=(0, 6))

        # Progression
        self.progress = ttk.Progressbar(self.root, mode="determinate")
        self.progress.pack(fill="x", padx=40, pady=4)

        self.lbl_progress = Label(self.root, text="", bg="#2b2b2b", fg="#aaaaaa")
        self.lbl_progress.pack()

        # Log
        log_frame = Frame(self.root, bg="#2b2b2b")
        log_frame.pack(fill="both", expand=True, padx=40, pady=8)

        self.log_box = Text(log_frame, height=10, bg="#1e1e1e", fg="#dddddd", font=("Menlo", 11),
                            relief="flat", insertbackground="white")
        scrollbar = Scrollbar(log_frame, command=self.log_box.yview)
        self.log_box.configure(yscrollcommand=scrollbar.set)
        self.log_box.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.log("Prêt. Déposez ou sélectionnez des fichiers .md.")

        # Convertir
        Button(self.root, text="Convertir en PDF", command=self.start_conversion,
               bg="#1f6aa5", fg="white", font=("Helvetica", 14, "bold"),
               relief="flat", pady=8).pack(fill="x", padx=40, pady=(5, 15))

    def setup_dnd(self):
        try:
            self.root.drop_target_register(DND_FILES)
            self.drop_frame.drop_target_register(DND_FILES)
            self.drop_frame.dnd_bind("<<Drop>>", self.on_drop)
        except Exception:
            pass

    def on_drop(self, event):
        files = self.parse_drop(event.data)
        md_files = [f for f in files if f.lower().endswith((".md", ".markdown"))]
        for f in md_files:
            if f not in self.selected_files:
                self.selected_files.append(f)
        self.update_label()
        if md_files:
            self.log(f"{len(md_files)} fichier(s) ajouté(s)")

    def parse_drop(self, data):
        files = []
        current = ""
        in_brace = False
        for c in data:
            if c == "{":
                in_brace = True
                current = ""
            elif c == "}":
                in_brace = False
                if current:
                    files.append(current)
                current = ""
            elif c == " " and not in_brace:
                if current:
                    files.append(current)
                current = ""
            else:
                current += c
        if current:
            files.append(current)
        return [f.strip() for f in files if f.strip()]

    def update_label(self):
        n = len(self.selected_files)
        if n == 0:
            self.lbl_files.config(text="Aucun fichier sélectionné")
            return
        names = ", ".join(Path(f).name for f in self.selected_files[:3])
        if n > 3:
            names += f" ... (+{n-3})"
        self.lbl_files.config(text=f"{n} fichier(s) : {names}")

    def log(self, msg):
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.root.update_idletasks()

    def select_files(self):
        files = filedialog.askopenfilenames(filetypes=[("Markdown", "*.md *.markdown")])
        for f in files:
            if f not in self.selected_files:
                self.selected_files.append(f)
        self.update_label()

    def select_output(self):
        d = filedialog.askdirectory()
        if d:
            self.output_dir = d
            self.lbl_output.config(text=f"Sortie : {d}")

    def convert_one(self, md_path, pdf_path):
        try:
            text = Path(md_path).read_text(encoding="utf-8")
            html = markdown.markdown(text, extensions=["extra", "nl2br"])
            full = f"""
            <html><head><meta charset="utf-8">
            <style>
            body {{ font-family: Helvetica; font-size: 11pt; line-height: 1.5; }}
            h1 {{ border-bottom: 2px solid #1f6aa5; }}
            h2 {{ border-bottom: 1px solid #ddd; }}
            code {{ background: #f4f4f4; }}
            pre {{ background: #f8f8f8; padding: 8px; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ccc; padding: 6px; }}
            </style></head><body>{html}</body></html>
            """
            with open(pdf_path, "wb") as f:
                status = pisa.CreatePDF(full, dest=f)
            return not status.err
        except Exception as e:
            self.log(f"  Erreur : {e}")
            return False

    def do_conversion(self):
        total = len(self.selected_files)
        ok = fail = 0
        for i, path in enumerate(self.selected_files):
            name = Path(path).name
            self.lbl_progress.config(text=f"{name} ({i+1}/{total})")
            self.progress["value"] = (i / total) * 100
            self.log(f"→ {name}")

            out = Path(self.output_dir) if self.output_dir else Path(path).parent
            out.mkdir(parents=True, exist_ok=True)
            pdf = out / f"{Path(path).stem}.pdf"

            if self.convert_one(path, pdf):
                self.log(f"  ✓ {pdf.name}")
                ok += 1
            else:
                self.log("  ✗ Échec")
                fail += 1
            self.progress["value"] = ((i + 1) / total) * 100

        self.lbl_progress.config(text="Terminé")
        messagebox.showinfo("Terminé", f"{ok} réussi(s), {fail} échec(s)")

    def start_conversion(self):
        if not self.selected_files:
            messagebox.showwarning("Aucun fichier", "Ajoutez des fichiers .md")
            return
        self.log_box.delete("1.0", "end")
        threading.Thread(target=self.do_conversion, daemon=True).start()


def main():
    if DND_AVAILABLE:
        root = TkinterDnD.Tk()
    else:
        root = Tk()
    app = MdToPdfApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
