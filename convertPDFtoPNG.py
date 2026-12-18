import queue
import threading
from io import BytesIO
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
import tkinter as tk
from typing import Callable, Sequence

import pymupdf
from PIL import Image, ImageOps


ProgressCallback = Callable[[int, int, str], None]


def convertir_pdf_a_imagenes(
    archivo_pdf: Path,
    carpeta_salida: Path,
    formato: str,
    informar_progreso: ProgressCallback | None = None,
) -> list[Path]:
    """Convierte cada página de un PDF en un archivo PNG o JPG."""
    if not archivo_pdf.is_file() or archivo_pdf.suffix.lower() != ".pdf":
        raise ValueError("Selecciona un archivo PDF válido.")

    formato = formato.upper()
    if formato not in {"PNG", "JPG"}:
        raise ValueError("El formato de salida debe ser PNG o JPG.")

    carpeta_salida.mkdir(parents=True, exist_ok=True)
    extension = ".png" if formato == "PNG" else ".jpg"

    with pymupdf.open(archivo_pdf) as documento:
        total = documento.page_count
        if total == 0:
            raise ValueError("El PDF no contiene páginas.")

        archivos_salida = [
            carpeta_salida / f"{archivo_pdf.stem}_pagina_{indice:03}{extension}"
            for indice in range(1, total + 1)
        ]
        existentes = [ruta.name for ruta in archivos_salida if ruta.exists()]
        if existentes:
            muestra = ", ".join(existentes[:3])
            raise FileExistsError(
                f"Ya existen archivos de salida ({muestra}). "
                "Elige otra carpeta o elimina esos archivos."
            )

        escala = 200 / 72
        for indice, pagina in enumerate(documento, start=1):
            if informar_progreso is not None:
                informar_progreso(
                    indice - 1, total, f"Procesando página {indice} de {total}..."
                )
            pixmap = pagina.get_pixmap(
                matrix=pymupdf.Matrix(escala, escala),
                colorspace=pymupdf.csRGB,
                alpha=False,
            )
            ruta_salida = archivos_salida[indice - 1]
            with Image.open(BytesIO(pixmap.tobytes("png"))) as rendered:
                imagen = rendered.convert("RGB")
            try:
                if formato == "PNG":
                    imagen.save(ruta_salida, format="PNG")
                else:
                    imagen.save(ruta_salida, format="JPEG", quality=95)
            finally:
                imagen.close()

            if informar_progreso is not None:
                informar_progreso(
                    indice, total, f"Página {indice} de {total}: {ruta_salida.name}"
                )

    return archivos_salida


def convertir_imagenes_a_pdf(
    archivos_imagen: Sequence[Path],
    archivo_pdf: Path,
    informar_progreso: ProgressCallback | None = None,
) -> Path:
    """Combina las imágenes seleccionadas en un PDF de varias páginas."""
    if not archivos_imagen:
        raise ValueError("Selecciona al menos una imagen.")
    if archivo_pdf.suffix.lower() != ".pdf":
        raise ValueError("El archivo de salida debe tener extensión .pdf.")

    imagenes: list[Image.Image] = []
    try:
        total = len(archivos_imagen)
        for indice, ruta in enumerate(archivos_imagen, start=1):
            if not ruta.is_file():
                raise FileNotFoundError(f"No se encontró la imagen: {ruta}")

            if informar_progreso is not None:
                informar_progreso(
                    indice - 1, total, f"Preparando imagen {indice} de {total}..."
                )
            with Image.open(ruta) as original:
                original.seek(0)
                original.load()
                orientada = ImageOps.exif_transpose(original)
                rgba = orientada.convert("RGBA")
                if "A" in rgba.getbands():
                    pagina = Image.new("RGB", rgba.size, "white")
                    pagina.paste(rgba, mask=rgba.getchannel("A"))
                    rgba.close()
                else:
                    pagina = rgba.convert("RGB")
                    rgba.close()
                imagenes.append(pagina)

            if informar_progreso is not None:
                informar_progreso(
                    indice, total, f"Imagen {indice} de {total}: {ruta.name}"
                )

        archivo_pdf.parent.mkdir(parents=True, exist_ok=True)
        if informar_progreso is not None:
            informar_progreso(total, total, f"Guardando PDF: {archivo_pdf.name}")
        imagenes[0].save(
            archivo_pdf,
            format="PDF",
            save_all=True,
            append_images=imagenes[1:],
            resolution=100.0,
        )
    finally:
        for imagen in imagenes:
            imagen.close()

    return archivo_pdf


def iniciar_interfaz() -> None:
    ventana = tk.Tk()
    ventana.title("Conversor de PDF e imágenes")
    ventana.geometry("780x610")
    ventana.minsize(680, 540)
    ventana.configure(bg="#18263B")

    colores = {
        "fondo": "#18263B",
        "panel": "#22334D",
        "texto": "#F1F5FB",
        "secundario": "#B5C3D8",
        "azul": "#55A6FF",
        "borde": "#354B69",
        "entrada": "#1B2B42",
    }
    estilo = ttk.Style(ventana)
    estilo.theme_use("clam")
    estilo.configure("TFrame", background=colores["fondo"])
    estilo.configure(
        "TLabel",
        background=colores["fondo"],
        foreground=colores["texto"],
        font=("Segoe UI", 10),
    )
    estilo.configure(
        "Muted.TLabel",
        background=colores["fondo"],
        foreground=colores["secundario"],
        font=("Segoe UI", 9),
    )
    estilo.configure(
        "TNotebook",
        background=colores["fondo"],
        borderwidth=0,
    )
    estilo.configure(
        "TNotebook.Tab",
        background="#35516F",
        foreground=colores["texto"],
        padding=(16, 10),
        font=("Segoe UI", 10, "bold"),
    )
    estilo.map(
        "TNotebook.Tab",
        background=[
            ("selected", "#A3E635"),
            ("active", "#4D6C8E"),
        ],
        foreground=[("selected", "#18263B")],
    )
    estilo.configure(
        "TButton",
        background=colores["panel"],
        foreground=colores["texto"],
        bordercolor=colores["borde"],
        padding=(12, 8),
        font=("Segoe UI", 9, "bold"),
    )
    estilo.map(
        "TButton",
        background=[("active", colores["azul"]), ("disabled", colores["panel"])],
        foreground=[("disabled", colores["secundario"])],
    )
    estilo.configure(
        "Accent.TButton",
        background=colores["azul"],
        foreground="#10233A",
        padding=(16, 10),
        font=("Segoe UI", 10, "bold"),
    )
    estilo.configure(
        "TEntry",
        fieldbackground=colores["entrada"],
        foreground=colores["texto"],
        insertcolor=colores["texto"],
        bordercolor=colores["borde"],
        padding=8,
    )
    estilo.configure(
        "Format.TCombobox",
        fieldbackground="#FFF3C4",
        background="#35516F",
        foreground="#18263B",
        arrowcolor="#FFF3C4",
        padding=8,
    )
    estilo.map(
        "Format.TCombobox",
        fieldbackground=[("readonly", "#FFF3C4")],
        foreground=[("readonly", "#18263B")],
    )
    ventana.option_add("*TCombobox*Listbox.background", "#FFF9E6")
    ventana.option_add("*TCombobox*Listbox.foreground", "#18263B")
    ventana.option_add("*TCombobox*Listbox.selectBackground", "#A3E635")
    ventana.option_add("*TCombobox*Listbox.selectForeground", "#18263B")
    estilo.configure(
        "Green.Horizontal.TProgressbar",
        troughcolor=colores["panel"],
        background="#22C55E",
        bordercolor=colores["panel"],
        thickness=12,
    )

    encabezado = ttk.Frame(ventana, padding=(28, 22, 28, 12))
    encabezado.pack(fill="x")
    ttk.Label(
        encabezado,
        text="Conversor PDF e imágenes",
        font=("Segoe UI", 20, "bold"),
    ).pack(anchor="w")
    ttk.Label(
        encabezado,
        text="Convierte páginas PDF o combina varias imágenes en un solo PDF.",
        style="Muted.TLabel",
    ).pack(anchor="w", pady=(4, 0))

    pestañas = ttk.Notebook(ventana)
    pestañas.pack(fill="both", expand=True, padx=28, pady=(8, 24))
    pestana_pdf = ttk.Frame(pestañas, padding=22)
    pestana_imagenes = ttk.Frame(pestañas, padding=22)
    pestañas.add(pestana_pdf, text="PDF a PNG / JPG")
    pestañas.add(pestana_imagenes, text="Imágenes a PDF")

    estado_pdf = tk.StringVar(value="Selecciona un archivo PDF para comenzar.")
    estado_imagenes = tk.StringVar(value="Añade una o varias imágenes.")
    ruta_pdf = tk.StringVar()
    carpeta_pdf = tk.StringVar()
    formato_imagen = tk.StringVar(value="PNG")
    archivos_imagen: list[Path] = []
    resultados: queue.Queue[tuple] = queue.Queue()
    controles: list[ttk.Widget] = []
    barras: dict[str, ttk.Progressbar] = {}
    estados = {"pdf": estado_pdf, "imagenes": estado_imagenes}
    trabajo_activo = False

    ttk.Label(
        pestana_pdf,
        text="Convierte todas las páginas de un PDF en imágenes.",
        style="Muted.TLabel",
        wraplength=650,
    ).pack(anchor="w", pady=(0, 14))
    ttk.Label(pestana_pdf, text="Archivo PDF").pack(anchor="w", pady=(0, 6))
    fila_pdf = ttk.Frame(pestana_pdf)
    fila_pdf.pack(fill="x")
    entrada_pdf = ttk.Entry(fila_pdf, textvariable=ruta_pdf, state="readonly")
    entrada_pdf.pack(side="left", fill="x", expand=True)
    boton_pdf = ttk.Button(fila_pdf, text="Seleccionar PDF")
    boton_pdf.pack(side="left", padx=(10, 0))

    ttk.Label(pestana_pdf, text="Carpeta de salida (opcional)").pack(
        anchor="w", pady=(16, 6)
    )
    fila_carpeta = ttk.Frame(pestana_pdf)
    fila_carpeta.pack(fill="x")
    entrada_carpeta = ttk.Entry(
        fila_carpeta, textvariable=carpeta_pdf, state="readonly"
    )
    entrada_carpeta.pack(side="left", fill="x", expand=True)
    boton_carpeta = ttk.Button(fila_carpeta, text="Elegir carpeta")
    boton_carpeta.pack(side="left", padx=(10, 0))

    ttk.Label(pestana_pdf, text="Formato de salida").pack(
        anchor="w", pady=(16, 6)
    )
    seleccion_formato = ttk.Combobox(
        pestana_pdf,
        textvariable=formato_imagen,
        values=("PNG", "JPG"),
        state="readonly",
        width=10,
        style="Format.TCombobox",
    )
    seleccion_formato.pack(anchor="w")

    ttk.Label(
        pestana_imagenes,
        text="Cada imagen seleccionada se convertirá en una página del PDF.",
        style="Muted.TLabel",
        wraplength=650,
    ).pack(anchor="w", pady=(0, 12))
    lista_frame = ttk.Frame(pestana_imagenes)
    lista_frame.pack(fill="both", expand=True)
    lista_archivos = tk.Listbox(
        lista_frame,
        selectmode=tk.EXTENDED,
        bg=colores["entrada"],
        fg=colores["texto"],
        selectbackground=colores["azul"],
        selectforeground="#10233A",
        relief="flat",
        highlightthickness=1,
        highlightbackground=colores["borde"],
        font=("Segoe UI", 9),
    )
    lista_archivos.pack(side="left", fill="both", expand=True)
    desplazamiento = ttk.Scrollbar(
        lista_frame, orient="vertical", command=lista_archivos.yview
    )
    desplazamiento.pack(side="right", fill="y")
    lista_archivos.configure(yscrollcommand=desplazamiento.set)

    fila_imagenes = ttk.Frame(pestana_imagenes)
    fila_imagenes.pack(fill="x", pady=(10, 0))
    boton_anadir = ttk.Button(fila_imagenes, text="Añadir imágenes")
    boton_anadir.pack(side="left")
    boton_quitar = ttk.Button(fila_imagenes, text="Quitar seleccionadas")
    boton_quitar.pack(side="left", padx=(8, 0))
    boton_limpiar = ttk.Button(fila_imagenes, text="Limpiar lista")
    boton_limpiar.pack(side="left", padx=(8, 0))

    def crear_progreso(
        contenedor: ttk.Frame, clave: str, variable_estado: tk.StringVar
    ) -> None:
        ttk.Label(
            contenedor, text="Progreso", font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(22, 8))
        barra = ttk.Progressbar(
            contenedor,
            style="Green.Horizontal.TProgressbar",
            mode="determinate",
            maximum=1,
            value=0,
        )
        barra.pack(fill="x", pady=(0, 9))
        ttk.Label(
            contenedor,
            textvariable=variable_estado,
            style="Muted.TLabel",
            wraplength=650,
        ).pack(anchor="w")
        barras[clave] = barra

    crear_progreso(pestana_pdf, "pdf", estado_pdf)
    crear_progreso(pestana_imagenes, "imagenes", estado_imagenes)

    boton_convertir_pdf = ttk.Button(
        pestana_pdf, text="Convertir a PNG / JPG", style="Accent.TButton"
    )
    boton_convertir_pdf.pack(anchor="e", pady=(18, 0))
    boton_convertir_imagenes = ttk.Button(
        pestana_imagenes, text="Convertir imágenes a PDF", style="Accent.TButton"
    )
    boton_convertir_imagenes.pack(anchor="e", pady=(18, 0))

    controles.extend(
        [
            boton_pdf,
            boton_carpeta,
            seleccion_formato,
            boton_anadir,
            boton_quitar,
            boton_limpiar,
            boton_convertir_pdf,
            boton_convertir_imagenes,
        ]
    )

    def elegir_pdf() -> None:
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo PDF",
            filetypes=[("Archivos PDF", "*.pdf")],
            parent=ventana,
        )
        if ruta:
            ruta_pdf.set(ruta)
            carpeta_pdf.set("")
            estado_pdf.set("PDF seleccionado. Está listo para convertir.")
            barras["pdf"].configure(maximum=1, value=0)

    def elegir_carpeta_salida() -> None:
        carpeta = filedialog.askdirectory(
            title="Seleccionar carpeta para las imágenes", parent=ventana
        )
        if carpeta:
            carpeta_pdf.set(carpeta)

    def anadir_imagenes() -> None:
        rutas = filedialog.askopenfilenames(
            title="Seleccionar una o varias imágenes",
            filetypes=[
                (
                    "Imágenes",
                    "*.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff *.webp",
                ),
                ("Todos los archivos", "*.*"),
            ],
            parent=ventana,
        )
        agregadas = 0
        for nombre in rutas:
            ruta = Path(nombre)
            if ruta not in archivos_imagen:
                archivos_imagen.append(ruta)
                lista_archivos.insert(tk.END, ruta.name)
                agregadas += 1
        if agregadas:
            estado_imagenes.set(
                f"{len(archivos_imagen)} imagen(es) seleccionada(s)."
            )
            barras["imagenes"].configure(maximum=1, value=0)

    def quitar_imagenes() -> None:
        indices = list(lista_archivos.curselection())
        for indice in reversed(indices):
            lista_archivos.delete(indice)
            archivos_imagen.pop(indice)
        estado_imagenes.set(
            f"{len(archivos_imagen)} imagen(es) seleccionada(s)."
            if archivos_imagen
            else "Añade una o varias imágenes."
        )

    def limpiar_imagenes() -> None:
        archivos_imagen.clear()
        lista_archivos.delete(0, tk.END)
        estado_imagenes.set("Añade una o varias imágenes.")
        barras["imagenes"].configure(maximum=1, value=0)

    def set_trabajo_activo(activo: bool) -> None:
        nonlocal trabajo_activo
        trabajo_activo = activo
        estado_control = "disabled" if activo else "normal"
        for control in controles:
            control.configure(state=estado_control)

    def iniciar_trabajo(clave: str, funcion: Callable[[ProgressCallback], object]):
        if trabajo_activo:
            return

        set_trabajo_activo(True)
        barras[clave].configure(maximum=1, value=0)

        def informar_progreso(actual: int, total: int, detalle: str) -> None:
            resultados.put(("progreso", clave, actual, total, detalle))

        def ejecutar() -> None:
            try:
                salida = funcion(informar_progreso)
            except Exception as error:
                resultados.put(("error", clave, str(error)))
            else:
                resultados.put(("completado", clave, salida))

        threading.Thread(target=ejecutar, daemon=True).start()

    def convertir_pdf() -> None:
        if trabajo_activo:
            return
        if not ruta_pdf.get():
            messagebox.showwarning(
                "Falta seleccionar un PDF",
                "Selecciona un archivo PDF antes de convertir.",
                parent=ventana,
            )
            return

        archivo = Path(ruta_pdf.get())
        carpeta = Path(carpeta_pdf.get()) if carpeta_pdf.get() else archivo.parent
        formato = formato_imagen.get()
        estado_pdf.set("Convirtiendo PDF a imágenes...")
        iniciar_trabajo(
            "pdf",
            lambda progreso: convertir_pdf_a_imagenes(
                archivo, carpeta, formato, progreso
            ),
        )

    def convertir_imagenes() -> None:
        if trabajo_activo:
            return
        if not archivos_imagen:
            messagebox.showwarning(
                "No hay imágenes",
                "Añade una o varias imágenes antes de crear el PDF.",
                parent=ventana,
            )
            return

        nombre_inicial = f"{archivos_imagen[0].stem}.pdf"
        ruta_salida = filedialog.asksaveasfilename(
            title="Guardar PDF",
            initialdir=str(archivos_imagen[0].parent),
            initialfile=nombre_inicial,
            defaultextension=".pdf",
            filetypes=[("Archivo PDF", "*.pdf")],
            parent=ventana,
        )
        if not ruta_salida:
            return

        destino = Path(ruta_salida)
        if destino.exists() and not messagebox.askyesno(
            "Confirmar reemplazo",
            f"El archivo «{destino.name}» ya existe. ¿Quieres reemplazarlo?",
            parent=ventana,
        ):
            return

        seleccion = tuple(archivos_imagen)
        estado_imagenes.set("Combinando las imágenes en un PDF...")
        iniciar_trabajo(
            "imagenes",
            lambda progreso: convertir_imagenes_a_pdf(
                seleccion, destino, progreso
            ),
        )

    boton_pdf.configure(command=elegir_pdf)
    boton_carpeta.configure(command=elegir_carpeta_salida)
    boton_anadir.configure(command=anadir_imagenes)
    boton_quitar.configure(command=quitar_imagenes)
    boton_limpiar.configure(command=limpiar_imagenes)
    boton_convertir_pdf.configure(command=convertir_pdf)
    boton_convertir_imagenes.configure(command=convertir_imagenes)

    def comprobar_resultados() -> None:
        while True:
            try:
                resultado = resultados.get_nowait()
            except queue.Empty:
                break

            tipo, clave = resultado[:2]
            if tipo == "progreso":
                _, _, actual, total, detalle = resultado
                barras[clave].configure(maximum=total, value=actual)
                estados[clave].set(f"{actual} de {total} completados — {detalle}")
            elif tipo == "completado":
                _, _, salida = resultado
                set_trabajo_activo(False)
                barras[clave].configure(value=barras[clave]["maximum"])
                if clave == "pdf":
                    cantidad = len(salida)
                    estados[clave].set(
                        f"Conversión completada: {cantidad} imagen(es) generada(s)."
                    )
                    detalle = "\n".join(str(ruta) for ruta in salida)
                    messagebox.showinfo(
                        "Conversión completada",
                        f"Se generaron {cantidad} imagen(es):\n\n{detalle}",
                        parent=ventana,
                    )
                else:
                    estados[clave].set(f"PDF creado: {salida}")
                    messagebox.showinfo(
                        "Conversión completada",
                        f"Se creó el PDF:\n{salida}",
                        parent=ventana,
                    )
            else:
                _, _, error = resultado
                set_trabajo_activo(False)
                estados[clave].set("La conversión no se pudo completar.")
                messagebox.showerror(
                    "Error de conversión", error, parent=ventana
                )

        ventana.after(100, comprobar_resultados)

    ventana.after(100, comprobar_resultados)
    ventana.mainloop()


if __name__ == "__main__":
    iniciar_interfaz()
