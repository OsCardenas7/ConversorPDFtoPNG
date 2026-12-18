# Conversor de PDF e imágenes

Aplicación de escritorio para convertir páginas de documentos PDF en imágenes PNG o JPG, y combinar imágenes en un documento PDF de varias páginas.

## Funciones

- Convierte todas las páginas de un PDF a PNG o JPG.
- Combina imágenes en un solo PDF, en el orden en que se seleccionan.
- Permite elegir la carpeta de salida para las imágenes.
- Muestra el progreso de las conversiones.
- Procesa los archivos localmente en el equipo.

## Requisitos

- Python 3.10 o posterior.
- Tkinter, incluido normalmente en las instalaciones oficiales de Python para Windows.

## Instalación

Clona el repositorio y entra en su carpeta:

```powershell
git clone https://github.com/OsCardenas7/ConversorPDFtoPNG.git
cd ConversorPDFtoPNG
```

Crea y activa un entorno virtual (opcional, pero recomendado) e instala las dependencias:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

En macOS o Linux, activa el entorno con:

```bash
source .venv/bin/activate
```

## Ejecución

```powershell
py convertPDFtoPNG.py
```

También puedes usar `python convertPDFtoPNG.py` si ese es el comando de Python configurado en tu sistema.

## Uso

1. Abre la pestaña **PDF a PNG / JPG**, selecciona un PDF y el formato de salida. La carpeta de salida es opcional; si no eliges una, las imágenes se guardan junto al PDF.
2. O bien, abre **Imágenes a PDF**, añade imágenes y selecciona dónde guardar el PDF.

Para crear un PDF se aceptan imágenes PNG, JPG/JPEG, BMP, GIF, TIFF y WebP. Si ya existen archivos de salida con los mismos nombres al convertir un PDF, el programa pide elegir otra carpeta o quitarlos antes de continuar.

## Dependencias

- [PyMuPDF](https://pymupdf.readthedocs.io/)
- [Pillow](https://pillow.readthedocs.io/)

Consulta también la [documentación en inglés](README.en.md).
