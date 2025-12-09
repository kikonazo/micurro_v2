"""
🏢 MiCurro v2.0 - Sistema de Gestión de Personal
===============================================

Aplicación moderna para gestión integral de recursos humanos.
"""

import sys
import os
import logging
from pathlib import Path

# Añadir el directorio src al path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    import customtkinter as ctk
except ImportError:
    print("❌ Error: CustomTkinter no está instalado")
    print("   Ejecute: pip install customtkinter")
    sys.exit(1)

from src.ui.main_window import MainWindow
from src.ui.splash_screen import mostrar_splash_screen
from src.utils.logger import setup_logger
from src.utils.config import Config
from src.utils.paths import ensure_user_directories
from src.database.db_manager import DatabaseManager

class MiCurroApp:
    """Clase principal de la aplicación."""
    
    def __init__(self):
        """Inicializa la aplicación."""
        # Asegurar que existen los directorios necesarios
        ensure_user_directories()

        self.config = Config()
        self.logger = setup_logger()
        self.db_manager = DatabaseManager(self.config, self.logger)
        self.main_window = None
        self.splash_window = None

        # Configurar tema de CustomTkinter
        ctk.set_appearance_mode(self.config.get('theme', 'dark'))
        ctk.set_default_color_theme(self.config.get('color_theme', 'blue'))
        
        self.logger.info("🚀 Iniciando MiCurro v2.0")
    
    def iniciar_app_principal(self):
        """Inicia la aplicación principal después del splash screen."""
        try:
            self.main_window = MainWindow(self.config, self.logger, self.db_manager)
            self.main_window.run()
        except Exception as e:
            self.logger.error(f"❌ Error ejecutando aplicación: {e}")
            raise

    def run(self):
        """Ejecuta la aplicación con splash screen."""
        try:
            # Crear ventana raíz de CTk para el splash
            root = ctk.CTk()
            root.withdraw()  # Ocultar ventana principal

            # Crear y mostrar splash
            from src.ui.splash_screen import SplashScreen
            splash = SplashScreen(duracion_total=5)

            if splash.cargar_imagenes():
                splash.crear_ventana()

                # Función que se ejecuta después del splash
                def after_splash():
                    # Detener animación
                    splash.animacion_activa = False

                    # Dar tiempo a que terminen los threads
                    import time
                    time.sleep(0.3)

                    # Cerrar splash de forma limpia
                    try:
                        if splash.window and splash.window.winfo_exists():
                            splash.window.quit()
                            splash.window.destroy()
                    except:
                        pass

                    # Cerrar ventana temporal
                    try:
                        root.quit()
                        root.destroy()
                    except:
                        pass

                    # Pequeña pausa antes de iniciar app principal
                    time.sleep(0.2)

                    # Iniciar aplicación principal
                    self.iniciar_app_principal()

                # Iniciar animación en thread
                import threading
                animation_thread = threading.Thread(target=splash.animar_imagenes, daemon=True)
                animation_thread.start()

                # Programar cierre del splash y inicio de app
                root.after(5500, after_splash)  # 5.5 segundos

                # Mantener el mainloop del splash
                root.mainloop()
            else:
                # Si no hay imágenes, iniciar directamente
                root.destroy()
                self.iniciar_app_principal()

        except Exception as e:
            self.logger.error(f"❌ Error en splash screen: {e}")
            # Si falla el splash, iniciar app directamente
            try:
                self.iniciar_app_principal()
            except:
                pass
            raise

        finally:
            self.logger.info("🔚 Cerrando MiCurro v2.0")

def main():
    """Función principal."""
    try:
        app = MiCurroApp()
        app.run()
    except KeyboardInterrupt:
        print("\n👋 Aplicación cerrada por el usuario")
    except Exception as e:
        print(f"❌ Error fatal: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
