"""
Splash Screen Animado - MiCurro v2.0
====================================

Pantalla de presentación con animaciones de las imágenes de Nissan.
"""

import customtkinter as ctk
from PIL import Image, ImageTk, ImageEnhance
from pathlib import Path
import threading
import time


class SplashScreen:
    """Pantalla de presentación animada."""

    def __init__(self, imagenes_path="logs/imagenes_nissan", duracion_total=5):
        """
        Inicializa el splash screen.

        Args:
            imagenes_path: Ruta a la carpeta con imágenes
            duracion_total: Duración total en segundos
        """
        from src.utils.paths import get_resource_path

        self.imagenes_path = get_resource_path(imagenes_path)
        self.duracion_total = duracion_total
        self.window = None
        self.canvas = None
        self.imagenes = []
        self.imagen_actual = 0
        self.alpha = 0.0
        self.animacion_activa = True

    def cargar_imagenes(self):
        """Carga todas las imágenes de la carpeta."""
        try:
            # Buscar todas las imágenes PNG en la carpeta
            archivos = sorted(self.imagenes_path.glob("*.png"))

            if not archivos:
                print("⚠️ No se encontraron imágenes en la carpeta")
                return False

            # Tamaño objetivo para las imágenes (más grande para pantalla completa)
            target_size = (600, 600)

            for archivo in archivos:
                try:
                    img = Image.open(archivo)
                    # Redimensionar manteniendo aspecto
                    img.thumbnail(target_size, Image.Resampling.LANCZOS)
                    self.imagenes.append(img)
                except Exception as e:
                    print(f"⚠️ Error cargando {archivo.name}: {e}")

            return len(self.imagenes) > 0

        except Exception as e:
            print(f"❌ Error cargando imágenes: {e}")
            return False

    def crear_ventana(self):
        """Crea la ventana del splash screen."""
        self.window = ctk.CTkToplevel()
        self.window.title("")

        # Configurar ventana
        self.window.overrideredirect(True)  # Sin bordes
        self.window.attributes('-topmost', True)  # Siempre encima

        # Obtener tamaño de pantalla completa
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()

        # Configurar geometría a pantalla completa (sin el flag -fullscreen que da conflicto)
        self.window.geometry(f"{screen_width}x{screen_height}+0+0")

        # Fondo con gradiente oscuro
        main_frame = ctk.CTkFrame(
            self.window,
            fg_color=("#1a1a1a", "#0a0a0a"),
            corner_radius=20
        )
        main_frame.pack(fill="both", expand=True)

        # Frame para las imágenes
        self.image_frame = ctk.CTkFrame(
            main_frame,
            fg_color="transparent"
        )
        self.image_frame.pack(expand=True, fill="both", padx=100, pady=100)

        # Label para la imagen
        self.image_label = ctk.CTkLabel(
            self.image_frame,
            text="",
            fg_color="transparent"
        )
        self.image_label.pack(expand=True)

        # Frame inferior con texto
        bottom_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        bottom_frame.pack(side="bottom", fill="x", padx=30, pady=30)

        # Título de la aplicación
        title_label = ctk.CTkLabel(
            bottom_frame,
            text="MiCurro v2.0",
            font=ctk.CTkFont(size=48, weight="bold"),
            text_color=("#ffffff", "#ffffff")
        )
        title_label.pack(pady=(0, 10))

        # Subtítulo
        subtitle_label = ctk.CTkLabel(
            bottom_frame,
            text="Sistema Integral de Gestión",
            font=ctk.CTkFont(size=24),
            text_color=("gray70", "gray70")
        )
        subtitle_label.pack(pady=(0, 20))

        # Barra de progreso
        self.progress_bar = ctk.CTkProgressBar(
            bottom_frame,
            width=600,
            height=12,
            corner_radius=6,
            progress_color="#3498db"
        )
        self.progress_bar.pack(pady=(10, 0))
        self.progress_bar.set(0)

        # Label de carga
        self.loading_label = ctk.CTkLabel(
            bottom_frame,
            text="Cargando...",
            font=ctk.CTkFont(size=16),
            text_color="gray60"
        )
        self.loading_label.pack(pady=(10, 0))

    def aplicar_fade(self, imagen, alpha):
        """
        Aplica efecto fade a una imagen.

        Args:
            imagen: Imagen PIL
            alpha: Nivel de transparencia (0.0 a 1.0)

        Returns:
            Imagen con transparencia aplicada
        """
        # Crear una copia de la imagen
        img_fade = imagen.copy()

        # Si la imagen no tiene canal alpha, agregarlo
        if img_fade.mode != 'RGBA':
            img_fade = img_fade.convert('RGBA')

        # Aplicar transparencia
        enhancer = ImageEnhance.Brightness(img_fade)
        img_fade = enhancer.enhance(alpha)

        return img_fade

    def animar_imagenes(self):
        """Anima las imágenes con efectos fade in/out."""
        if not self.imagenes:
            return

        # Calcular duración por imagen
        duracion_por_imagen = self.duracion_total / len(self.imagenes)
        fade_steps = 20  # Pasos para el fade
        fade_duration = 0.3  # Duración del fade en segundos

        tiempo_inicio = time.time()

        for idx, imagen in enumerate(self.imagenes):
            if not self.animacion_activa or not self.window_existe():
                break

            # Fade In
            for step in range(fade_steps):
                if not self.animacion_activa or not self.window_existe():
                    break

                alpha = step / fade_steps
                img_fade = self.aplicar_fade(imagen, alpha)

                # Convertir a CTkImage
                ctk_img = ctk.CTkImage(
                    light_image=img_fade,
                    dark_image=img_fade,
                    size=(imagen.width, imagen.height)
                )

                # Actualizar en el thread principal
                if self.window_existe():
                    self.window.after(0, lambda img=ctk_img: self.actualizar_imagen(img))

                time.sleep(fade_duration / fade_steps)

            # Mantener imagen visible
            tiempo_mantener = duracion_por_imagen - (2 * fade_duration)
            time.sleep(max(0.1, tiempo_mantener))

            # Fade Out
            for step in range(fade_steps, 0, -1):
                if not self.animacion_activa or not self.window_existe():
                    break

                alpha = step / fade_steps
                img_fade = self.aplicar_fade(imagen, alpha)

                ctk_img = ctk.CTkImage(
                    light_image=img_fade,
                    dark_image=img_fade,
                    size=(imagen.width, imagen.height)
                )

                if self.window_existe():
                    self.window.after(0, lambda img=ctk_img: self.actualizar_imagen(img))

                time.sleep(fade_duration / fade_steps)

            # Actualizar progreso solo si la ventana existe
            if self.window_existe():
                progreso = (idx + 1) / len(self.imagenes)
                try:
                    self.window.after(0, lambda p=progreso: self.actualizar_progreso(p))
                except:
                    pass

            # Actualizar texto de carga solo si la ventana existe
            mensajes = [
                "Inicializando sistema...",
                "Cargando módulos...",
                "Configurando interfaz...",
                "Casi listo..."
            ]
            if idx < len(mensajes) and self.window_existe():
                try:
                    self.window.after(0, lambda msg=mensajes[idx]: self.actualizar_texto(msg))
                except:
                    pass

        # Animación completada
        self.animacion_activa = False
        # Dar tiempo para que se complete la última actualización
        time.sleep(0.2)

    def window_existe(self):
        """Verifica si la ventana existe y está activa."""
        try:
            return self.window and self.window.winfo_exists()
        except:
            return False

    def actualizar_progreso(self, progreso):
        """Actualiza la barra de progreso de forma segura."""
        try:
            if self.window_existe() and hasattr(self, 'progress_bar'):
                self.progress_bar.set(progreso)
        except:
            pass

    def actualizar_texto(self, texto):
        """Actualiza el texto de carga de forma segura."""
        try:
            if self.window_existe() and hasattr(self, 'loading_label'):
                self.loading_label.configure(text=texto)
        except:
            pass

    def actualizar_imagen(self, ctk_img):
        """Actualiza la imagen en el label."""
        try:
            self.image_label.configure(image=ctk_img)
            self.image_label.image = ctk_img  # Mantener referencia
        except:
            pass

    def cerrar(self):
        """Cierra el splash screen de forma limpia."""
        try:
            self.animacion_activa = False
            if self.window and self.window.winfo_exists():
                # Cancelar todos los after pendientes
                self.window.after_cancel('all')
                # Destruir la ventana
                self.window.quit()
                self.window.destroy()
        except:
            pass

    def mostrar(self, callback=None):
        """
        Muestra el splash screen.

        Args:
            callback: Función a ejecutar al terminar
        """
        # Cargar imágenes
        if not self.cargar_imagenes():
            print("⚠️ No se pudieron cargar las imágenes, iniciando sin splash screen")
            if callback:
                callback()
            return

        # Crear ventana
        self.crear_ventana()

        # Iniciar animación en thread separado
        animation_thread = threading.Thread(target=self.animar_imagenes, daemon=True)
        animation_thread.start()

        # Programar cierre y callback
        def finalizar():
            self.animacion_activa = False
            time.sleep(0.5)
            if self.window and self.window.winfo_exists():
                self.window.after(0, self.cerrar)
            if callback:
                # Esperar un poco antes de ejecutar callback
                time.sleep(0.3)
                callback()

        # Thread para finalizar después del tiempo total
        finalize_thread = threading.Thread(
            target=finalizar,
            daemon=True
        )
        finalize_thread.start()


def mostrar_splash_screen(duracion=5, callback=None):
    """
    Función helper para mostrar el splash screen.

    Args:
        duracion: Duración total en segundos
        callback: Función a ejecutar al terminar
    """
    splash = SplashScreen(duracion_total=duracion)
    splash.mostrar(callback)

    return splash.window

