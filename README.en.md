# PDF and Image Converter

A desktop application for converting PDF pages to PNG or JPG images and combining images into a multi-page PDF document.

## Features

- Converts every page of a PDF to PNG or JPG.
- Combines images into one PDF in the order they are selected.
- Lets you choose an output folder for converted images.
- Shows conversion progress.
- Processes files locally on your computer.

## Requirements

- Python 3.10 or later.
- Tkinter, normally included with official Python installers for Windows.

## Installation

Clone the repository and open its folder:

```powershell
git clone https://github.com/OsCardenas7/ConversorPDFtoPNG.git
cd ConversorPDFtoPNG
```

Create and activate a virtual environment (optional, but recommended), then install the dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

On macOS or Linux, activate the environment with:

```bash
source .venv/bin/activate
```

## Run

```powershell
py convertPDFtoPNG.py
```

You can also use `python convertPDFtoPNG.py` if that is the Python command configured on your system.

## Usage

1. Open the **PDF to PNG / JPG** tab, select a PDF, and choose an output format. The output folder is optional; if you do not choose one, images are saved next to the PDF.
2. Or open the **Images to PDF** tab, add images, and choose where to save the PDF.

PNG, JPG/JPEG, BMP, GIF, TIFF, and WebP images are accepted when creating a PDF. If output files with the same names already exist when converting a PDF, choose another folder or remove those files before continuing.

## Dependencies

- [PyMuPDF](https://pymupdf.readthedocs.io/)
- [Pillow](https://pillow.readthedocs.io/)

See the [Spanish documentation](README.md).
