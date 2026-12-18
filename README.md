# ConversorPDFtoPNG

Aplicación de escritorio desarrollada en Python para convertir documentos PDF en imágenes PNG o JPG y combinar múltiples imágenes en documentos PDF de varias páginas.

Cuenta con una interfaz gráfica que permite realizar ambas operaciones, seleccionar archivos y carpetas de destino y visualizar el progreso de cada proceso.

## 🚀 Características principales

### PDF a imágenes
- Conversión de todas las páginas de un PDF a imágenes.
- Exportación en formatos PNG y JPG.
- Selección de carpeta de destino.
- Renderizado de páginas a una resolución aproximada de 200 DPI.
- Generación de archivos independientes por página.
- Validación de archivos y prevención de sobrescrituras accidentales.

### Imágenes a PDF
- Unión de múltiples imágenes en un solo documento PDF.
- Organización de las imágenes según el orden de selección.
- Compatibilidad con PNG, JPG, JPEG, BMP, GIF, TIFF y WebP.
- Corrección de orientación mediante metadatos EXIF.
- Gestión de transparencias durante la generación del PDF.

### Interfaz y procesamiento
- Interfaz gráfica con pestañas independientes.
- Barra de progreso.
- Información del proceso en ejecución.
- Procesamiento en segundo plano.
- Validación de archivos y manejo de errores.

## 🛠️ Tecnologías utilizadas

- **Python:** lenguaje principal.
- **Tkinter / ttk:** desarrollo de interfaz gráfica.
- **PyMuPDF:** lectura y renderizado de documentos PDF.
- **Pillow:** procesamiento y conversión de imágenes.
- **Threading:** ejecución de tareas en segundo plano.
- **Queue:** comunicación entre los procesos y la interfaz.
- **Pathlib:** gestión de rutas y archivos.

## 📋 Requisitos

- Python 3.10 o posterior.
- Tkinter.
- PyMuPDF.
- Pillow.

## 📦 Instalación

Clona el repositorio:

```bash
git clone https://github.com/OsCardenas7/ConversorPDFtoPNG.git
cd ConversorPDFtoPNG
```

Crea un entorno virtual:

```bash
py -m venv .venv
```

Actívalo en Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instala las dependencias:

```bash
py -m pip install -r requirements.txt
```

## ▶️ Ejecución

Inicia la aplicación:

```bash
py convertPDFtoPNG.py
```

También puedes utilizar:

```bash
python convertPDFtoPNG.py
```

## 📖 Funcionamiento

**PDF a PNG / JPG**

1. Abre la pestaña PDF a PNG / JPG.
2. Selecciona el documento PDF.
3. Escoge el formato de salida.
4. Selecciona una carpeta de destino si lo deseas.
5. Inicia la conversión y consulta el progreso.

**Imágenes a PDF**

1. Abre la pestaña Imágenes a PDF.
2. Añade las imágenes que deseas combinar.
3. Organiza su selección en el orden requerido.
4. Selecciona la ubicación y el nombre del PDF.
5. Inicia el proceso de generación.

## 🔒 Procesamiento local

Los archivos se procesan localmente en el equipo. La aplicación no necesita cargar los documentos a un servicio externo para realizar las conversiones.

## 👨‍💻 Autor

**Oscar Cárdenas**

Ingeniero de Sistemas | Especialista en Desarrollo de Software

- GitHub: https://github.com/OsCardenas7
- LinkedIn: https://www.linkedin.com/in/oscar-cardenas-aroca-a9a82522b/

---

Proyecto personal desarrollado con fines prácticos y de aprendizaje en programación, procesamiento de documentos y desarrollo de aplicaciones de escritorio.
