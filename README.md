# Convertisseur Markdown → PDF (Desktop)

Application desktop simple pour convertir plusieurs fichiers `.md` en PDF de qualité.

## Fonctionnalités

- Sélection multiple de fichiers Markdown
- Conversion en lot
- Barre de progression
- Choix du dossier de destination
- Support de la plupart des éléments Markdown (titres, listes, tableaux, code, liens, images relatives)
- Coloration syntaxique des blocs de code
- Mise en page propre (A4, marges, styles)

## Installation

### 1. Prérequis

- Python 3.9 ou supérieur
- Sur **Windows** : Python depuis [python.org](https://www.python.org/downloads/) (cochez "Add Python to PATH")
- Sur **macOS** : `brew install python` ou depuis python.org
- Sur **Linux** : Python est généralement déjà présent. Il peut falloir installer les dépendances système de WeasyPrint :

```bash
# Ubuntu / Debian
sudo apt install python3-pip python3-tk libpango-1.0-0 libharfbuzz0b libpangoft2-1.0-0

# Fedora
sudo dnf install python3-pip python3-tkinter pango
```

### 2. Installer les dépendances Python

```bash
pip install -r requirements.txt
```

### 3. Lancer l'application

```bash
python md_to_pdf_app.py
```

## Utilisation

1. **Glisser-déposer** : déposez directement un ou plusieurs fichiers `.md` dans la zone prévue
2. Ou cliquez sur **Sélectionner les fichiers .md**
3. (Optionnel) Cliquez sur **Dossier de sortie** pour changer la destination
4. Cliquez sur **Convertir en PDF**
5. Les PDF sont générés avec le même nom que les fichiers source (extension `.pdf`)

L'interface utilise le **thème sombre**.

## Personnalisation

Le style du PDF se trouve dans la fonction `get_css()` du fichier `md_to_pdf_app.py`. Vous pouvez modifier les polices, couleurs, marges, etc.

## Packaging (optionnel)

Pour créer un exécutable autonome :

```bash
pip install pyinstaller
pyinstaller --onefile --windowed md_to_pdf_app.py
```

L'exécutable se trouvera dans le dossier `dist/`.

## Limitations connues

- Les images doivent être dans le même dossier que le fichier `.md` (ou chemins relatifs corrects)
- Les mathématiques LaTeX ne sont pas supportées nativement (on peut les ajouter plus tard avec MathJax si besoin)
- WeasyPrint peut demander des bibliothèques système sur Linux (voir ci-dessus)

## Améliorations possibles

- Prévisualisation
- Choix de thème (clair/sombre)
- Support des mathématiques
- Glisser-déposer de fichiers
- Export avec table des matières

---

Créé pour une conversion Markdown → PDF simple, rapide et de bonne qualité.
