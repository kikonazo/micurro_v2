"""
Visor de PowerPoint - Visualización de presentaciones
=====================================================

Permite visualizar archivos PowerPoint (.pptx) dentro de la aplicación
convirtiendo cada diapositiva a imagen.
"""

import customtkinter as ctk
from tkinter import messagebox
from pathlib import Path
from PIL import Image, ImageTk
import io
import os


class VisorPowerPoint(ctk.CTkToplevel):
    """Ventana para visualizar archivos PowerPoint."""

    def __init__(self, parent, archivo_path: str, proyecto_nombre: str = ""):
        """
        Inicializa el visor de PowerPoint.

        Args:
            parent: Ventana padre
            archivo_path: Ruta al archivo .pptx
            proyecto_nombre: Nombre del proyecto (opcional)
        """
        super().__init__(parent)

        self.archivo_path = Path(archivo_path)
        self.proyecto_nombre = proyecto_nombre
        self.slides = []  # Lista de imágenes PIL
        self.slide_actual = 0
        self.zoom_level = 1.0
        self.logger_msg = ""  # Para mensajes de log

        # Verificar que el archivo existe
        if not self.archivo_path.exists():
            messagebox.showerror(
                "Error",
                f"El archivo no existe:\n{archivo_path}",
                parent=parent
            )
            self.destroy()
            return

        # Configurar ventana
        titulo = f"📊 {self.archivo_path.name}"
        if proyecto_nombre:
            titulo += f" - {proyecto_nombre}"
        self.title(titulo)

        # Obtener tamaño de pantalla
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        # Tamaño de ventana (85% de pantalla)
        window_width = int(screen_width * 0.85)
        window_height = int(screen_height * 0.85)

        # Centrar ventana
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")

        # Hacer modal
        self.transient(parent)
        self.grab_set()

        # Crear interfaz
        self._crear_interfaz()

        # Cargar presentación
        self._cargar_presentacion()

        # Traer al frente
        self.lift()
        self.focus_force()

    def _crear_interfaz(self):
        """Crea la interfaz del visor."""

        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # === BARRA SUPERIOR: Controles ===
        controls_frame = ctk.CTkFrame(main_frame, height=60)
        controls_frame.pack(fill="x", pady=(0, 10))
        controls_frame.pack_propagate(False)

        # Información
        info_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        info_frame.pack(side="left", fill="y", padx=10)

        self.info_label = ctk.CTkLabel(
            info_frame,
            text="Cargando presentación...",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.info_label.pack(anchor="w", pady=(10, 0))

        self.slide_label = ctk.CTkLabel(
            info_frame,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        self.slide_label.pack(anchor="w")

        # Controles de navegación
        nav_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        nav_frame.pack(side="right", fill="y", padx=10)

        # Botón anterior
        self.btn_anterior = ctk.CTkButton(
            nav_frame,
            text="⬅️ Anterior",
            command=self._slide_anterior,
            width=120,
            height=35,
            state="disabled"
        )
        self.btn_anterior.pack(side="left", padx=5, pady=10)

        # Botón siguiente
        self.btn_siguiente = ctk.CTkButton(
            nav_frame,
            text="Siguiente ➡️",
            command=self._slide_siguiente,
            width=120,
            height=35,
            state="disabled"
        )
        self.btn_siguiente.pack(side="left", padx=5, pady=10)

        # Separador
        ctk.CTkFrame(nav_frame, width=2, fg_color="gray").pack(side="left", fill="y", padx=10, pady=10)

        # Zoom
        zoom_frame = ctk.CTkFrame(nav_frame, fg_color="transparent")
        zoom_frame.pack(side="left", padx=5, pady=10)

        ctk.CTkLabel(
            zoom_frame,
            text="🔍",
            font=ctk.CTkFont(size=16)
        ).pack(side="left", padx=(0, 5))

        self.btn_zoom_out = ctk.CTkButton(
            zoom_frame,
            text="➖",
            command=self._zoom_out,
            width=40,
            height=35,
            state="disabled"
        )
        self.btn_zoom_out.pack(side="left", padx=2)

        self.zoom_label = ctk.CTkLabel(
            zoom_frame,
            text="100%",
            font=ctk.CTkFont(size=12),
            width=60
        )
        self.zoom_label.pack(side="left", padx=5)

        self.btn_zoom_in = ctk.CTkButton(
            zoom_frame,
            text="➕",
            command=self._zoom_in,
            width=40,
            height=35,
            state="disabled"
        )
        self.btn_zoom_in.pack(side="left", padx=2)

        self.btn_zoom_fit = ctk.CTkButton(
            zoom_frame,
            text="⬜",
            command=self._zoom_fit,
            width=40,
            height=35,
            state="disabled"
        )
        self.btn_zoom_fit.pack(side="left", padx=2)

        # === ÁREA DE VISUALIZACIÓN ===
        viewer_frame = ctk.CTkFrame(main_frame)
        viewer_frame.pack(fill="both", expand=True)

        # Canvas para la diapositiva
        self.canvas_frame = ctk.CTkFrame(viewer_frame, fg_color="black")
        self.canvas_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.slide_label_img = ctk.CTkLabel(
            self.canvas_frame,
            text="",
            fg_color="black"
        )
        self.slide_label_img.pack(fill="both", expand=True)

        # === BARRA INFERIOR ===
        bottom_frame = ctk.CTkFrame(main_frame, fg_color="transparent", height=50)
        bottom_frame.pack(fill="x", pady=(10, 0))
        bottom_frame.pack_propagate(False)

        # Botón Abrir en PowerPoint
        btn_abrir_ppt = ctk.CTkButton(
            bottom_frame,
            text="📂 Abrir en PowerPoint",
            command=self._abrir_en_powerpoint,
            width=180,
            height=35,
            fg_color="#0078D4",
            hover_color="#106EBE"
        )
        btn_abrir_ppt.pack(side="left", padx=5, pady=5)

        # Botón Cerrar
        btn_cerrar = ctk.CTkButton(
            bottom_frame,
            text="Cerrar",
            command=self.destroy,
            width=100,
            height=35,
            fg_color="gray",
            hover_color="#5a5a5a"
        )
        btn_cerrar.pack(side="right", padx=5, pady=5)

    def _cargar_presentacion(self):
        """Carga la presentación PowerPoint y convierte a imágenes."""
        try:
            # Intentar método alternativo con win32com (más estable)
            if os.name == 'nt':
                self._cargar_con_win32com()
            else:
                # En Linux/Mac, usar LibreOffice
                self._cargar_con_libreoffice()

        except ImportError as e:
            messagebox.showwarning(
                "Librerías No Disponibles",
                f"No se pudieron cargar las librerías necesarias:\n{str(e)}\n\n"
                "Se abrirá con PowerPoint.",
                parent=self
            )
            self._abrir_en_powerpoint()
            self.destroy()

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Error cargando presentación:\n{str(e)}\n\n"
                "Se abrirá con PowerPoint.",
                parent=self
            )
            self._abrir_en_powerpoint()
            self.destroy()

    def _cargar_con_win32com(self):
        """Carga la presentación usando win32com (más estable que comtypes)."""
        powerpoint = None
        presentation = None

        try:
            import win32com.client
            import pythoncom
            import tempfile

            self.info_label.configure(text="Abriendo PowerPoint...")
            self.update()

            # Inicializar COM
            pythoncom.CoInitialize()

            # Crear directorio temporal
            temp_dir = Path(tempfile.mkdtemp())

            # Inicializar PowerPoint
            powerpoint = win32com.client.Dispatch("PowerPoint.Application")

            # NO configurar Visible - causa error en algunas versiones
            # powerpoint.Visible = False  # ❌ Esto causa el error
            # En su lugar, minimizar la ventana
            try:
                powerpoint.WindowState = 2  # ppWindowMinimized
            except:
                pass  # Si falla, continuar de todas formas

            powerpoint.DisplayAlerts = 0

            # Abrir presentación
            presentation = powerpoint.Presentations.Open(
                str(self.archivo_path.absolute()),
                ReadOnly=True,
                Untitled=False,
                WithWindow=False
            )

            total_slides = presentation.Slides.Count

            if total_slides == 0:
                presentation.Close()
                powerpoint.Quit()
                pythoncom.CoUninitialize()
                messagebox.showwarning("Advertencia", "La presentación no tiene diapositivas.", parent=self)
                self.destroy()
                return

            self.info_label.configure(text=f"Convirtiendo {total_slides} diapositivas...")
            self.slide_label.configure(text="Por favor espera...")
            self.update()

            # Exportar cada diapositiva como imagen
            for i in range(1, total_slides + 1):
                try:
                    slide = presentation.Slides(i)
                    output_path = temp_dir / f"slide_{i}.png"

                    # Exportar slide
                    slide.Export(str(output_path), "PNG", 1920, 1080)

                    # Cargar imagen
                    if output_path.exists():
                        img = Image.open(output_path)
                        self.slides.append(img)

                    # Actualizar progreso
                    self.info_label.configure(text=f"Convirtiendo diapositiva {i}/{total_slides}...")
                    self.update()

                except Exception as e:
                    self.logger_msg = f"Error en slide {i}: {str(e)}"
                    continue

            # Verificar que se exportó al menos una diapositiva
            if not self.slides:
                raise Exception("No se pudo exportar ninguna diapositiva")

            # Cerrar PowerPoint de forma segura
            try:
                if presentation:
                    presentation.Close()
            except:
                pass

            try:
                if powerpoint:
                    powerpoint.Quit()
            except:
                pass

            # Limpiar COM
            pythoncom.CoUninitialize()

            # Mostrar primera diapositiva
            self.info_label.configure(text=f"✅ {len(self.slides)} diapositivas cargadas")
            self._habilitar_controles()
            self._mostrar_slide()

        except ImportError:
            # Si win32com no está disponible, intentar con comtypes
            raise ImportError("win32com no disponible, intentar comtypes")

        except Exception as e:
            # Limpiar recursos
            try:
                if presentation:
                    presentation.Close()
            except:
                pass

            try:
                if powerpoint:
                    powerpoint.Quit()
            except:
                pass

            try:
                pythoncom.CoUninitialize()
            except:
                pass

            raise Exception(f"Error con win32com: {str(e)}")

    def _cargar_con_comtypes(self):
        """Carga la presentación usando comtypes (Windows con PowerPoint instalado)."""
        powerpoint = None
        presentation = None

        try:
            import comtypes.client
            import tempfile
            import shutil

            self.info_label.configure(text="Abriendo PowerPoint...")
            self.update()

            # Limpiar cache de comtypes si existe
            try:
                import comtypes.gen
                gen_dir = Path(comtypes.gen.__path__[0])
                if gen_dir.exists():
                    # Eliminar archivos de cache antiguos
                    for item in gen_dir.iterdir():
                        if item.name.startswith('_') and item.is_file():
                            try:
                                item.unlink()
                            except:
                                pass
            except:
                pass

            # Crear directorio temporal
            temp_dir = Path(tempfile.mkdtemp())

            # Inicializar PowerPoint - usar GetActiveObject primero si está abierto
            try:
                powerpoint = comtypes.client.GetActiveObject("PowerPoint.Application")
            except:
                # Si no está abierto, crear nueva instancia
                powerpoint = comtypes.client.CreateObject("PowerPoint.Application")

            # Configurar PowerPoint
            powerpoint.Visible = 0  # Oculto
            powerpoint.DisplayAlerts = 0  # Sin alertas

            # Abrir presentación
            presentation = powerpoint.Presentations.Open(
                str(self.archivo_path.absolute()),
                ReadOnly=1,  # Solo lectura
                Untitled=0,  # No sin título
                WithWindow=0  # Sin ventana
            )

            total_slides = presentation.Slides.Count

            if total_slides == 0:
                presentation.Close()
                powerpoint.Quit()
                messagebox.showwarning("Advertencia", "La presentación no tiene diapositivas.", parent=self)
                self.destroy()
                return

            self.info_label.configure(text=f"Convirtiendo {total_slides} diapositivas...")
            self.slide_label.configure(text="Por favor espera...")
            self.update()

            # Exportar cada diapositiva como imagen
            for i in range(1, total_slides + 1):
                try:
                    slide = presentation.Slides(i)
                    output_path = temp_dir / f"slide_{i}.png"

                    # Exportar slide (formato "PNG")
                    slide.Export(str(output_path), "PNG", 1920, 1080)

                    # Cargar imagen
                    if output_path.exists():
                        img = Image.open(output_path)
                        self.slides.append(img)
                    else:
                        raise Exception(f"No se pudo exportar slide {i}")

                    # Actualizar progreso
                    self.info_label.configure(text=f"Convirtiendo diapositiva {i}/{total_slides}...")
                    self.update()

                except Exception as e:
                    self.logger_msg = f"Error en slide {i}: {str(e)}"
                    continue

            # Verificar que se exportó al menos una diapositiva
            if not self.slides:
                raise Exception("No se pudo exportar ninguna diapositiva")

            # Cerrar PowerPoint de forma segura
            try:
                if presentation:
                    presentation.Close()
            except:
                pass

            try:
                if powerpoint:
                    powerpoint.Quit()
            except:
                pass

            # Mostrar primera diapositiva
            self.info_label.configure(text=f"✅ {len(self.slides)} diapositivas cargadas")
            self._habilitar_controles()
            self._mostrar_slide()

        except Exception as e:
            # Limpiar recursos
            try:
                if presentation:
                    presentation.Close()
            except:
                pass

            try:
                if powerpoint:
                    powerpoint.Quit()
            except:
                pass

            raise Exception(f"Error con comtypes: {str(e)}")

    def _cargar_con_libreoffice(self):
        """Carga la presentación usando LibreOffice (Linux/Mac)."""
        try:
            import subprocess
            import tempfile

            self.info_label.configure(text="Convirtiendo con LibreOffice...")
            self.update()

            # Crear directorio temporal
            temp_dir = Path(tempfile.mkdtemp())

            # Convertir PPTX a PDF usando LibreOffice
            pdf_path = temp_dir / "presentation.pdf"

            subprocess.run([
                'libreoffice',
                '--headless',
                '--convert-to', 'pdf',
                '--outdir', str(temp_dir),
                str(self.archivo_path)
            ], check=True, capture_output=True)

            # Ahora convertir PDF a imágenes
            if pdf_path.exists():
                from pdf2image import convert_from_path

                self.info_label.configure(text="Generando imágenes...")
                self.update()

                images = convert_from_path(str(pdf_path), dpi=200)
                self.slides = images

                self.info_label.configure(text=f"✅ {len(images)} diapositivas cargadas")
                self._habilitar_controles()
                self._mostrar_slide()
            else:
                raise Exception("No se pudo generar el PDF")

        except Exception as e:
            raise Exception(f"Error con LibreOffice: {str(e)}")

    def _habilitar_controles(self):
        """Habilita los controles después de cargar."""
        self.btn_siguiente.configure(state="normal")
        self.btn_zoom_in.configure(state="normal")
        self.btn_zoom_out.configure(state="normal")
        self.btn_zoom_fit.configure(state="normal")

    def _mostrar_slide(self):
        """Muestra la diapositiva actual."""
        if not self.slides or self.slide_actual >= len(self.slides):
            return

        try:
            # Obtener imagen de la diapositiva
            img = self.slides[self.slide_actual].copy()

            # Aplicar zoom
            if self.zoom_level != 1.0:
                new_width = int(img.width * self.zoom_level)
                new_height = int(img.height * self.zoom_level)
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

            # Convertir a CTkImage
            ctk_img = ctk.CTkImage(
                light_image=img,
                dark_image=img,
                size=(img.width, img.height)
            )

            # Mostrar en label
            self.slide_label_img.configure(image=ctk_img)
            self.slide_label_img.image = ctk_img  # Mantener referencia

            # Actualizar información
            self.slide_label.configure(
                text=f"Diapositiva {self.slide_actual + 1} de {len(self.slides)}"
            )

            # Actualizar estado de botones
            self.btn_anterior.configure(state="normal" if self.slide_actual > 0 else "disabled")
            self.btn_siguiente.configure(
                state="normal" if self.slide_actual < len(self.slides) - 1 else "disabled"
            )

        except Exception as e:
            messagebox.showerror("Error", f"Error mostrando diapositiva:\n{e}", parent=self)

    def _slide_anterior(self):
        """Navega a la diapositiva anterior."""
        if self.slide_actual > 0:
            self.slide_actual -= 1
            self._mostrar_slide()

    def _slide_siguiente(self):
        """Navega a la siguiente diapositiva."""
        if self.slide_actual < len(self.slides) - 1:
            self.slide_actual += 1
            self._mostrar_slide()

    def _zoom_in(self):
        """Aumenta el zoom."""
        if self.zoom_level < 3.0:
            self.zoom_level += 0.25
            self.zoom_label.configure(text=f"{int(self.zoom_level * 100)}%")
            self._mostrar_slide()

    def _zoom_out(self):
        """Reduce el zoom."""
        if self.zoom_level > 0.25:
            self.zoom_level -= 0.25
            self.zoom_label.configure(text=f"{int(self.zoom_level * 100)}%")
            self._mostrar_slide()

    def _zoom_fit(self):
        """Ajusta el zoom para que quepa en pantalla."""
        self.zoom_level = 1.0
        self.zoom_label.configure(text="100%")
        self._mostrar_slide()

    def _abrir_en_powerpoint(self):
        """Abre el archivo con PowerPoint o la aplicación predeterminada."""
        try:
            if os.name == 'nt':  # Windows
                os.startfile(str(self.archivo_path))
            else:  # Linux/Mac
                import subprocess
                subprocess.call(('open' if os.name == 'darwin' else 'xdg-open', str(self.archivo_path)))

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"No se pudo abrir el archivo:\n{e}",
                parent=self
            )

