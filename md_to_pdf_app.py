#!/usr/bin/env python3
"""
Convertisseur Markdown → PDF (Desktop)
Application simple pour convertir plusieurs fichiers .md en PDF.
Avec glisser-déposer et thème sombre.
"""

import os
import sys
import threading
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
import markdown
from weasyprint import HTML, CSS
from pygments.formatters import HtmlFormatter

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    DND_AVAILABLE = True
except ImportError:
    DND_AVAILABLE = False
    print("tkinterdnd2 non installé — glisser-déposer désactivé.")

# Thème sombre forcé
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class MdToPdfApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Convertisseur Markdown → PDF")
        self.geometry("720x620")
        self.minsize(640, 560)

        # Variables
        self.selected_files = []
        self.output_dir = None
        self.is_converting = False

        self.create_widgets()
        self.setup_drag_and_drop()

    def create_widgets(self):
        # Titre
        title = ctk.CTkLabel(
            self,
            text="Convertisseur Markdown → PDF",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=(18, 6))

        subtitle = ctk.CTkLabel(
            self,
            text="Glissez-déposez vos fichiers .md ou utilisez le bouton",
            font=ctk.CTkFont(size=13),
            text_color="gray70"
        )
        subtitle.pack(pady=(0, 12))

        # Zone de glisser-déposer
        self.drop_frame = ctk.CTkFrame(
            self,
            height=90,
            corner_radius=12,
            border_width=2,
            border_color="#3a3a3a"
        )
        self.drop_frame.pack(pady=8, padx=40, fill="x")
        self.drop_frame.pack_propagate(False)

        self.drop_label = ctk.CTkLabel(
            self.drop_frame,
            text="Déposez vos fichiers .md ici",
            font=ctk.CTkFont(size=15),
            text_color="gray60"
        )
        self.drop_label.pack(expand=True)

        # Boutons de sélection
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=8, padx=40, fill="x")

        self.btn_select = ctk.CTkButton(
            btn_frame,
            text="Sélectionner les fichiers .md",
            command=self.select_files,
            height=38,
            font=ctk.CTkFont(size=14)
        )
        self.btn_select.pack(side="left", expand=True, padx=(0, 8))

        self.btn_output = ctk.CTkButton(
            btn_frame,
            text="Dossier de sortie",
            command=self.select_output_dir,
            height=38,
            font=ctk.CTkFont(size=14),
            fg_color="#4a4a4a",
            hover_color="#5a5a5a"
        )
        self.btn_output.pack(side="left", expand=True)

        # Info fichiers sélectionnés
        self.lbl_files = ctk.CTkLabel(
            self,
            text="Aucun fichier sélectionné",
            font=ctk.CTkFont(size=12),
            wraplength=640
        )
        self.lbl_files.pack(pady=6)

        self.lbl_output = ctk.CTkLabel(
            self,
            text="Dossier de sortie : même dossier que les fichiers sources",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        )
        self.lbl_output.pack(pady=(0, 8))

        # Barre de progression
        self.progress = ctk.CTkProgressBar(self)
        self.progress.pack(pady=6, padx=40, fill="x")
        self.progress.set(0)

        self.lbl_progress = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12))
        self.lbl_progress.pack(pady=(0, 6))

        # Zone de log
        self.log_box = ctk.CTkTextbox(self, height=160, font=ctk.CTkFont(size=12))
        self.log_box.pack(pady=8, padx=40, fill="both", expand=True)
        self.log("Prêt. Glissez-déposez des fichiers .md ou utilisez le bouton.")

        # Bouton Convertir
        self.btn_convert = ctk.CTkButton(
            self,
            text="Convertir en PDF",
            command=self.start_conversion,
            height=44,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#1f6aa5",
            hover_color="#144870"
        )
        self.btn_convert.pack(pady=(10, 18), padx=40, fill="x")

    def setup_drag_and_drop(self):
        """Active le glisser-déposer si tkinterdnd2 est disponible."""
        if not DND_AVAILABLE:
            self.drop_label.configure(text="Glisser-déposer non disponible\n(installez tkinterdnd2)")
            return

        try:
            # Intégration TkinterDnD avec CustomTkinter
            self.TkdndVersion = TkinterDnD._require(self)
            self.drop_frame.drop_target_register(DND_FILES)
            self.drop_frame.dnd_bind("<<Drop>>", self.on_drop)
            self.drop_frame.dnd_bind("<<DragEnter>>", self.on_drag_enter)
            self.drop_frame.dnd_bind("<<DragLeave>>", self.on_drag_leave)
        except Exception as e:
            self.log(f"Glisser-déposer non activé : {e}")

    def on_drag_enter(self, event):
        self.drop_frame.configure(border_color="#1f6aa5")
        self.drop_label.configure(text="Relâchez pour ajouter les fichiers", text_color="#1f6aa5")

    def on_drag_leave(self, event):
        self.drop_frame.configure(border_color="#3a3a3a")
        self.drop_label.configure(text="Déposez vos fichiers .md ici", text_color="gray60")

    def on_drop(self, event):
        self.on_drag_leave(None)
        # tkinterdnd2 renvoie les chemins entre accolades sur certains OS
        raw = event.data
        files = self.parse_drop_paths(raw)
        md_files = [f for f in files if f.lower().endswith((".md", ".markdown"))]

        if md_files:
            # Ajouter sans doublons
            for f in md_files:
                if f not in self.selected_files:
                    self.selected_files.append(f)
            self.update_files_label()
            self.log(f"{len(md_files)} fichier(s) ajouté(s) par glisser-déposer.")
        else:
            self.log("Aucun fichier .md détecté dans le dépôt.")

    def parse_drop_paths(self, data: str) -> list:
        """Parse les chemins renvoyés par tkinterdnd2 (gère les accolades Windows)."""
        files = []
        if not data:
            return files
        # Format typique : {C:/path with spaces/file.md} {C:/other.md}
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
            names += f" ... (+{count - 3})"
        self.lbl_files.configure(text=f"{count} fichier(s) sélectionné(s) : {names}")

    def log(self, message: str):
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.update_idletasks()

    def select_files(self):
        files = filedialog.askopenfilenames(
            title="Sélectionner les fichiers Markdown",
            filetypes=[("Fichiers Markdown", "*.md *.markdown"), ("Tous les fichiers", "*.*")]
        )
        if files:
            for f in files:
                if f not in self.selected_files:
                    self.selected_files.append(f)
            self.update_files_label()
            self.log(f"{len(files)} fichier(s) ajouté(s).")

    def select_output_dir(self):
        directory = filedialog.askdirectory(title="Choisir le dossier de sortie")
        if directory:
            self.output_dir = directory
            self.lbl_output.configure(text=f"Dossier de sortie : {directory}")
            self.log(f"Dossier de sortie défini : {directory}")

    def get_css(self) -> str:
        """CSS pour un PDF propre et lisible."""
        pygments_css = HtmlFormatter(style="friendly").get_style_defs(".codehilite")
        return f"""
        @page {{
            size: A4;
            margin: 2cm;
            @bottom-center {{
                content: counter(page);
                font-size: 10pt;
                color: #666;
            }}
        }}
        body {{
            font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
            font-size: 11pt;
            line-height: 1.6;
            color: #222;
        }}
        h1, h2, h3, h4, h5, h6 {{
            color: #1a1a1a;
            margin-top: 1.4em;
            margin-bottom: 0.5em;
            page-break-after: avoid;
        }}
        h1 {{ font-size: 22pt; border-bottom: 2px solid #1f6aa5; padding-bottom: 0.3em; }}
        h2 {{ font-size: 16pt; border-bottom: 1px solid #ddd; padding-bottom: 0.2em; }}
        h3 {{ font-size: 13pt; }}
        p {{ margin: 0.8em 0; }}
        a {{ color: #1f6aa5; text-decoration: none; }}
        code {{
            background: #f4f4f4;
            padding: 0.15em 0.4em;
            border-radius: 3px;
            font-family: "Consolas", "Monaco", monospace;
            font-size: 0.9em;
        }}
        pre {{
            background: #f8f8f8;
            padding: 1em;
            border-radius: 6px;
            overflow-x: auto;
            page-break-inside: avoid;
        }}
        pre code {{
            background: none;
            padding: 0;
        }}
        {pygments_css}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 1em 0;
            page-break-inside: avoid;
        }}
        th, td {{
            border: 1px solid #ddd;
            padding: 8px 12px;
            text-align: left;
        }}
        th {{
            background: #f0f0f0;
            font-weight: bold;
        }}
        blockquote {{
            border-left: 4px solid #1f6aa5;
            margin: 1em 0;
            padding: 0.5em 1em;
            background: #f9f9f9;
            color: #555;
        }}
        ul, ol {{ margin: 0.8em 0; padding-left: 1.5em; }}
        img {{ max-width: 100%; height: auto; }}
        """

    def convert_file(self, md_path: str, output_path: str) -> bool:
        """Convertit un fichier Markdown en PDF."""
        try:
            with open(md_path, "r", encoding="utf-8") as f:
                md_content = f.read()

            html_content = markdown.markdown(
                md_content,
                extensions=[
                    "extra",
                    "codehilite",
                    "toc",
                    "nl2br",
                    "sane_lists",
                ],
                extension_configs={
                    "codehilite": {
                        "css_class": "codehilite",
                        "guess_lang": True,
                    }
                }
            )

            full_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>{Path(md_path).stem}</title>
            </head>
            <body>
                {html_content}
            </body>
            </html>
            """

            HTML(string=full_html, base_url=str(Path(md_path).parent)).write_pdf(
                output_path,
                stylesheets=[CSS(string=self.get_css())]
            )
            return True

        except Exception as e:
            self.log(f"  Erreur : {e}")
            return False

    def conversion_thread(self):
        """Thread de conversion pour ne pas bloquer l'interface."""
        total = len(self.selected_files)
        success = 0
        failed = 0

        for i, md_path in enumerate(self.selected_files):
            if not self.is_converting:
                break

            filename = Path(md_path).name
            self.lbl_progress.configure(text=f"Conversion de {filename} ({i+1}/{total})")
            self.progress.set(i / total)
            self.log(f"→ {filename}")

            if self.output_dir:
                out_dir = Path(self.output_dir)
            else:
                out_dir = Path(md_path).parent

            out_dir.mkdir(parents=True, exist_ok=True)
            pdf_path = out_dir / f"{Path(md_path).stem}.pdf"

            if self.convert_file(md_path, str(pdf_path)):
                self.log(f"  ✓ Créé : {pdf_path.name}")
                success += 1
            else:
                self.log(f"  ✗ Échec pour {filename}")
                failed += 1

            self.progress.set((i + 1) / total)

        self.is_converting = False
        self.btn_convert.configure(state="normal", text="Convertir en PDF")
        self.lbl_progress.configure(text="Terminé")
        self.progress.set(1)

        summary = f"Terminé : {success} réussi(s), {failed} échec(s)."
        self.log(summary)
        messagebox.showinfo("Conversion terminée", summary)

    def start_conversion(self):
        if not self.selected_files:
            messagebox.showwarning("Aucun fichier", "Veuillez d'abord sélectionner ou déposer des fichiers .md.")
            return

        if self.is_converting:
            return

        self.is_converting = True
        self.btn_convert.configure(state="disabled", text="Conversion en cours...")
        self.progress.set(0)
        self.log_box.delete("1.0", "end")
        self.log(f"Début de la conversion de {len(self.selected_files)} fichier(s)...\n")

        thread = threading.Thread(target=self.conversion_thread, daemon=True)
        thread.start()


def main():
    app = MdToPdfApp()
    app.mainloop()


if __name__ == "__main__":
    main()
