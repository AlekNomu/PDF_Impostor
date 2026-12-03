# PDF Impostor

[![Tests](https://github.com/AlekNomu/PDF_Impostor/actions/workflows/tests.yml/badge.svg?branch=develop)](https://github.com/AlekNomu/PDF_Impostor/actions/workflows/tests.yml)

**PDF imposition** software for printing your own planners, notebooks, booklets and magazines.

It reorders the pages of a PDF and lays them out **two by two** on landscape sheets: once
printed double-sided, folded and gathered, the pages read in the right order.

<p align="center">
  <img src="docs/images/main_window.png" alt="PDF Impostor main window" width="560">
</p>

> The user interface is in French. In this document, UI labels are quoted as they appear on
> screen, followed by their English meaning.

---

## Contents

- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Understanding imposition](#understanding-imposition)
  - [Before / after](#before--after)
  - [Signatures](#signatures)
  - [Duplex modes](#duplex-modes)
  - [Advanced options](#advanced-options)
- [Command-line mode](#command-line-mode)
- [Configuration](#configuration)
- [Development](#development)

---

## Features

- **2-up** imposition (two pages side by side on each side of a sheet)
- Adjustable **signatures**: from 1 sheet per signature up to magazine mode (a single signature)
- Automatic **blank pages** to complete the last signature
- Three **duplex modes**: automatic duplex printer, or manual flipping
- Schematic **preview** showing where each page lands on each sheet
- **Advanced options**: zoom, inside offset, creep compensation, printer centring
- Named setting **profiles** (e.g. "A5 planner")
- Recent files, drag-and-drop a PDF onto the window, keyboard shortcuts
- **CLI mode** for scripts and batch processing
- Standalone Windows executable (`.exe`)

---

## Installation

### Option 1: Windows executable

Download the latest version from the
[Releases](https://github.com/AlekNomu/PDF_Impostor/releases/latest) page. Python is not
required.

- `PDF-Impostor-<version>.exe`: a single file, just run it.
- `PDF-Impostor-<version>-windows.zip`: unzip it and run `PDF Impostor.exe` (starts faster).

The executable is not signed, so Windows SmartScreen may warn about an unknown publisher:
click *More info*, then *Run anyway*.

### Option 2: from source

Requirements: **Python 3.10 or later**.

```bash
git clone <repository-url>
cd PDF_Impostor
pip install -r requirements.txt
python main.py
```

---

## Usage

1. **Pick the source PDF**: *Parcourir…* (Browse) button, *Récents ▾* (Recent) menu, `Ctrl+O`,
   or drag-and-drop the file onto the window. The output path is filled in automatically
   (`<name>_imposed.pdf`).
2. **Set the sheets per signature** (*Feuilles par signature*; 0 = magazine, see
   [Signatures](#signatures)).
3. **Choose the duplex mode** (*Mode recto-verso*) that matches your printer.
4. Check the result in the **Aperçu** (Preview) tab.
5. Click **Imposer le PDF** (Impose PDF), or press `Enter`.
6. Print the generated PDF **double-sided, flip on short edge**, then fold and bind.

<p align="center">
  <img src="docs/images/imposition_done.png" alt="Imposition complete dialog" width="520">
</p>

When it finishes, a summary shows the number of pages, sheets and signatures, and offers to open
the PDF. If blank pages need to be added, the application asks for confirmation first.

The **Guide** button (top right) opens a built-in cheat sheet.

> **Sheet size.** An imposed sheet is twice as wide as a source page: **A5** pages give
> **landscape A4** sheets, A4 pages give landscape A3 sheets. Dimensions are read from the
> first page of the PDF.

---

## Understanding imposition

### Before / after

To make a booklet, you don't print pages in order 1, 2, 3… Take a 20-page A5 notebook. Once
folded, the outermost sheet carries pages 1, 2, 19 and 20, and the centre sheet carries pages
10 and 11. PDF Impostor works out this order and produces a print-ready PDF:

<p align="center">
  <img src="docs/images/before_after.png" alt="Source pages, then imposed sheets" width="760">
</p>

Each physical sheet is **2 pages of the imposed PDF** (front then back) and carries
**4 pages** of the original document.

### Signatures

A **signature** is a group of sheets folded together. The *Feuilles par signature*
(sheets per signature) setting controls their size:

| Sheets / signature | Pages / signature | Typical use |
|:---:|:---:|---|
| **0** (Magazine) | all | Stapled booklets, magazines, zines |
| 1 | 4 | Quick test |
| 4 | 16 | Planners, sewn notebooks |
| 8 | 32 | Thicker books |

- **Magazine mode (0)**: all sheets are nested into a single signature, folded in the middle
  and stapled. Simple, but beyond about ten sheets the booklet gets thick and
  [creep](#creep-compensation) becomes visible.
- **Several signatures**: each signature is folded separately, then they are stacked and bound
  (sewing, glue). This is how thick books and planners are made.

The **Aperçu** (Preview) tab shows, sheet by sheet, which page goes where (R = front,
V = back, **—** = blank page). Clicking a sheet highlights its signature; `Ctrl` + mouse wheel
zooms.

<table>
  <tr>
    <td align="center"><img src="docs/images/preview_magazine.png" alt="Preview in magazine mode" width="360"></td>
    <td align="center"><img src="docs/images/preview_signatures.png" alt="Preview with 2-sheet signatures" width="360"></td>
  </tr>
  <tr>
    <td align="center"><b>Magazine</b>: 20 pages → 1 signature of 5 sheets</td>
    <td align="center"><b>2 sheets / signature</b>: 20 pages → 3 signatures</td>
  </tr>
</table>

**Blank pages.** A signature always holds `4 × sheets` pages. If the page count is not a
multiple of that, blank pages complete the last signature. In the right-hand example:
3 signatures of 8 pages = 24 pages, so **4 blank pages** (at the end of the document).
To avoid them, pick a number of sheets that divides the document (here 5 sheets = 20 pages),
or add pages to the source PDF yourself.

#### Algorithm

For a signature of N sheets (4N pages, numbered 0 to 4N−1), two pointers start at both ends
and move towards the centre:

```
Sheet 1  front:  4N−1 | 0        back:  1 | 4N−2
Sheet 2  front:  4N−3 | 2        back:  3 | 4N−4
…
```

Each side takes the highest and the lowest remaining pages. The code lives in
`_signature_page_order` ([impostor/core/imposition.py](impostor/core/imposition.py)).

### Duplex modes

The mode does not change *which* pages go on each sheet, only **the order of the sides in the
PDF**, to match how paper goes back through the printer.

| Mode | Order of sides in the PDF | How to print |
|---|---|---|
| **Auto recto-verso** (automatic duplex) | F1, B1, F2, B2, … | Duplex printer, *flip on short edge*. |
| **Manuel + assemblage** (manual, collated) | F1, F2, …, then B1, B2, … | Print the fronts, put the stack back in the tray **as is**, print the backs. |
| **Manuel sans assemblage** (manual, not collated) | F1, F2, …, then backs **in reverse order** (halves swapped) | Print the fronts, **flip** the stack, print the backs. |

> Test on 2 or 3 sheets before printing a whole planner: every printer flips paper a little
> differently.

### Advanced options

<p align="center">
  <img src="docs/images/advanced_options.png" alt="Advanced options and profiles" width="560">
</p>

Offsets are expressed in **typographic points** (1 pt ≈ 0.35 mm; 10 pt ≈ 3.5 mm).

#### Zoom

Scales each page down before placing it on the sheet (0.5 to 1.0). Useful when the printer
cannot print to the edge: `0.95` leaves a margin of about 2.5 % on each side. The page stays
centred in its half of the sheet.

#### Inside offset

*Décalage intérieur* — binding margin. A **positive value pushes both pages away from the
fold** (outwards), symmetrically, to leave room for sewing or glue. A negative value moves them
towards the fold.

#### Creep compensation

When sheets are nested, the centre sheets **stick out** at the fore-edge. When the booklet is
trimmed, they lose more paper and their outer margin shrinks: this is *creep*.

The compensation shifts the content of each sheet **towards the fold**, more so the closer the
sheet is to the centre of its signature: `offset = value × sheet depth` (0 for the outermost
sheet). With 6 pt, the 5th sheet of a signature is shifted by 24 pt:

<p align="center">
  <img src="docs/images/creep.png" alt="Effect of creep compensation on the outermost and centre sheets" width="620">
</p>

The thicker the paper, the higher the value. A good starting point is the thickness of one
sheet: about 0.1 mm, i.e. ~0.3 pt, for 80 gsm paper. The cumulative offset grows with the
number of sheets per signature.

#### Printer centring

*Centrage imprimante* — shifts **the whole sheet** horizontally (positive = to the right) to
correct a printer that does not print exactly in the centre. Print a test sheet, measure the
offset and enter half of it.

#### Profiles

The **Profils** block saves all settings (signature, duplex mode, advanced options) under a
name, so they can be reloaded in one click.

---

## Command-line mode

```bash
python main.py impose document.pdf document_imposed.pdf --sps 4 --duplex AUTO_DUPLEX
```

| Option | Description | Default |
|---|---|---|
| `--sps N` | Sheets per signature (`0` = magazine) | `0` |
| `--duplex MODE` | `AUTO_DUPLEX`, `MANUAL_COLLATE` or `MANUAL_NO_COLLATE` | `AUTO_DUPLEX` |
| `--debug` | Verbose logging | off |

```
$ python main.py impose notebook.pdf notebook_imposed.pdf --sps 2 --duplex MANUAL_COLLATE
Succès : notebook_imposed.pdf
   Pages : 20  |  Feuilles : 6  |  Signatures : 3
```

---

## Configuration

Preferences (last settings, recent files, profiles, window size) are stored in:

- Windows: `%APPDATA%\PDFImpostor\settings.json`
- Linux / macOS: `~/.config/PDFImpostor/settings.json`

Deleting this file restores the default settings.

---

## Development

### Tests and code quality

```bash
pip install -r requirements.txt pytest ruff mypy

python -m pytest tests/ -v     # tests
ruff check .                   # lint
ruff format .                  # formatting
```

### Building the Windows .exe

```bash
pip install -r requirements.txt   # includes PyInstaller

python build.py               # → "dist/PDF Impostor/PDF Impostor.exe" (folder, faster startup)
python build.py --onefile     # → "dist/PDF Impostor.exe" (single file)
python build.py --debug       # build with a console, for troubleshooting
```

### Publishing a release

The **Release** workflow ([.github/workflows/release.yml](.github/workflows/release.yml))
builds both executables on every pull request to `main`; they can be downloaded from the run's
*Artifacts*. When the pull request is merged, it publishes a GitHub release tagged
`v<version>` with the `.exe`, the `.zip` and their checksums.

To publish a new version:

1. Bump `version` in `pyproject.toml` and `VERSION` in `impostor/gui/main_window.py`.
2. Add a `## [x.y.z]` section to [CHANGELOG.md](CHANGELOG.md): it becomes the release notes.
3. Open a pull request from `develop` to `main` and merge it.

The workflow fails if the two version numbers differ or if the changelog section is missing.
If the release for the current version already exists, it publishes nothing.

---

## License

MIT
