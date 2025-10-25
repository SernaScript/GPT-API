import os
import time
import threading
import logging
from dotenv import load_dotenv
import google.generativeai as genai
import requests
import pyperclip
import pyautogui
from pynput import keyboard
from pynput.keyboard import Key, Listener

# Cargar variables de entorno
load_dotenv()

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("text_analyzer.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


class TextAnalyzer:
    def __init__(self):
        self.api_choice = os.getenv("DEFAULT_API", "gemini")
        self.last_response = ""
        self.listener = None
        self.typing_active = False
        self.setup_apis()
        self.setup_hotkeys()

    def setup_apis(self):
        """Configurar las APIs de IA"""
        # Configurar Gemini
        gemini_key = os.getenv("GEMINI_API_KEY")
        if gemini_key:
            genai.configure(api_key=gemini_key)
            self.gemini_model = genai.GenerativeModel("gemini-2.0-flash-001")
            logger.info("Gemini API configurada correctamente")
        else:
            self.gemini_model = None
            logger.warning("Gemini API key no configurada")

        # OpenAI key
        self.openai_key = os.getenv("OPENAI_API_KEY")
        if self.openai_key:
            logger.info("OpenAI API key configurada correctamente")
        else:
            logger.warning("OpenAI API key no configurada")

    def setup_hotkeys(self):
        """Configurar atajos de teclado globales"""
        # Variables para rastrear teclas presionadas
        self.pressed_keys = set()

        # Configurar listener de teclado
        self.listener = Listener(
            on_press=self.on_key_press, on_release=self.on_key_release
        )

        logger.info("Atajos de teclado configurados:")
        logger.info("   Ctrl+F1: Analizar texto seleccionado")
        logger.info("   Ctrl+F2: Escribir respuesta en campo activo")
        logger.info("   Ctrl+F3: Cambiar API")
        logger.info("   Ctrl+F6: Parar escritura")
        logger.info("   Ctrl+F7: Cerrar aplicacion")

    def on_key_press(self, key):
        """Manejar tecla presionada"""
        try:
            # Agregar tecla al conjunto de teclas presionadas
            if hasattr(key, "char") and key.char:
                self.pressed_keys.add(key.char.lower())
            elif key == Key.ctrl_l or key == Key.ctrl_r:
                self.pressed_keys.add("ctrl")
            elif key == Key.f1:
                self.pressed_keys.add("f1")
            elif key == Key.f2:
                self.pressed_keys.add("f2")
            elif key == Key.f3:
                self.pressed_keys.add("f3")
            elif key == Key.f4:
                self.pressed_keys.add("f4")
            elif key == Key.f6:
                self.pressed_keys.add("f6")
            elif key == Key.f7:
                self.pressed_keys.add("f7")

            # Verificar combinaciones de teclas
            self.check_hotkeys()

        except AttributeError:
            pass

    def on_key_release(self, key):
        """Manejar tecla liberada"""
        try:
            # Remover tecla del conjunto
            if hasattr(key, "char") and key.char:
                self.pressed_keys.discard(key.char.lower())
            elif key == Key.ctrl_l or key == Key.ctrl_r:
                self.pressed_keys.discard("ctrl")
            elif key == Key.f1:
                self.pressed_keys.discard("f1")
            elif key == Key.f2:
                self.pressed_keys.discard("f2")
            elif key == Key.f3:
                self.pressed_keys.discard("f3")
            elif key == Key.f4:
                self.pressed_keys.discard("f4")
            elif key == Key.f6:
                self.pressed_keys.discard("f6")
            elif key == Key.f7:
                self.pressed_keys.discard("f7")

        except AttributeError:
            pass

    def check_hotkeys(self):
        """Verificar si se presionó alguna combinación de teclas"""
        # Ctrl+F1: Analizar texto
        if "ctrl" in self.pressed_keys and "f1" in self.pressed_keys:
            self.pressed_keys.clear()  # Limpiar para evitar múltiples activaciones
            threading.Thread(target=self.analyze_selected_text, daemon=True).start()

        # Ctrl+F2: Escribir respuesta
        elif "ctrl" in self.pressed_keys and "f2" in self.pressed_keys:
            self.pressed_keys.clear()
            threading.Thread(target=self.type_last_response, daemon=True).start()

        # Ctrl+F3: Cambiar API
        elif "ctrl" in self.pressed_keys and "f3" in self.pressed_keys:
            self.pressed_keys.clear()
            threading.Thread(target=self.switch_api, daemon=True).start()

        # Ctrl+F6: Parar escritura
        elif "ctrl" in self.pressed_keys and "f6" in self.pressed_keys:
            self.pressed_keys.clear()
            threading.Thread(target=self.stop_typing, daemon=True).start()

        # Ctrl+F7: Cerrar aplicación
        elif "ctrl" in self.pressed_keys and "f7" in self.pressed_keys:
            self.pressed_keys.clear()
            threading.Thread(target=self.exit_application, daemon=True).start()

    def get_selected_text(self):
        """Obtener texto seleccionado usando Ctrl+C"""
        try:
            # Guardar contenido actual del portapapeles
            original_clipboard = pyperclip.paste()

            # Simular Ctrl+C para copiar texto seleccionado
            pyautogui.hotkey("ctrl", "c")

            # Esperar un momento para que se copie
            time.sleep(0.2)

            # Obtener el texto copiado
            selected_text = pyperclip.paste()

            # Restaurar contenido original del portapapeles
            pyperclip.copy(original_clipboard)

            return selected_text.strip()

        except Exception as e:
            logger.error(f"Error al obtener texto seleccionado: {e}")
            return ""

    def analyze_selected_text(self):
        """Analizar texto seleccionado con IA"""
        try:
            logger.info("Analizando texto seleccionado...")

            # Obtener texto seleccionado
            selected_text = self.get_selected_text()

            if not selected_text:
                logger.warning("No se encontro texto seleccionado")
                self.show_notification("No hay texto seleccionado")
                return

            logger.info(f"Texto a analizar: {selected_text[:100]}...")

            # Analizar con IA
            if self.api_choice == "gemini":
                response = self.analyze_with_gemini(selected_text)
            else:
                response = self.analyze_with_openai(selected_text)

            self.last_response = response
            logger.info(f"Respuesta obtenida: {response[:100]}...")

            # Mostrar notificación
            self.show_notification(f"Analisis completado con {self.api_choice.upper()}")

        except Exception as e:
            logger.error(f"Error al analizar texto: {e}")
            self.show_notification(f"Error: {str(e)}")

    def analyze_with_gemini(self, text):
        """Analizar texto con Gemini"""
        if not self.gemini_model:
            raise Exception("API key de Gemini no configurada")

        prompt = f"""Responde de forma directa y concisa en español. No uses caracteres especiales ni documentes código. Sé concreto:

{text}"""

        response = self.gemini_model.generate_content(prompt)
        return response.text

    def analyze_with_openai(self, text):
        """Analizar texto con OpenAI"""
        if not self.openai_key:
            raise Exception("API key de OpenAI no configurada")

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.openai_key}",
        }

        data = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {
                    "role": "user",
                    "content": f"Responde de forma directa y concisa en español. No uses caracteres especiales ni documentes código. Sé concreto:\n\n{text}",
                }
            ],
            "max_tokens": 1000,
        }

        response = requests.post(
            "https://api.openai.com/v1/chat/completions", headers=headers, json=data
        )

        if response.status_code != 200:
            raise Exception(f"Error de API: {response.status_code} - {response.text}")

        result = response.json()
        return result["choices"][0]["message"]["content"]

    def type_last_response(self):
        """Escribir la última respuesta directamente en el campo activo"""
        if not self.last_response:
            logger.warning("No hay respuesta para escribir")
            self.show_notification("No hay respuesta para escribir")
            return

        try:
            # Pequeña pausa para asegurar que el usuario esté en el campo correcto
            time.sleep(0.5)

            # Activar flag de escritura
            self.typing_active = True
            logger.info("Iniciando escritura...")

            # Escribir la respuesta carácter por carácter como si fuera una persona
            for char in self.last_response:
                if not self.typing_active:  # Verificar si se debe parar
                    logger.info("Escritura detenida por el usuario")
                    self.show_notification("Escritura detenida")
                    return
                pyautogui.write(char)
                time.sleep(0.005)  # Velocidad más rápida

            # Desactivar flag al terminar
            self.typing_active = False
            logger.info("Respuesta escrita en el campo activo")
            self.show_notification("Respuesta escrita en el campo activo")

        except Exception as e:
            self.typing_active = False
            logger.error(f"Error al escribir respuesta: {e}")
            self.show_notification(f"Error al escribir: {str(e)}")

    def stop_typing(self):
        """Parar la escritura en curso"""
        if self.typing_active:
            self.typing_active = False
            logger.info("Deteniendo escritura...")
            self.show_notification("Escritura detenida")
        else:
            logger.info("No hay escritura en curso")
            self.show_notification("No hay escritura en curso")

    def switch_api(self):
        """Cambiar entre APIs"""
        if self.api_choice == "gemini":
            if self.openai_key:
                self.api_choice = "openai"
                logger.info("Cambiado a OpenAI")
                self.show_notification("API cambiada a OpenAI")
            else:
                logger.warning("OpenAI no configurado")
                self.show_notification("OpenAI no configurado")
        else:
            if self.gemini_model:
                self.api_choice = "gemini"
                logger.info("Cambiado a Gemini")
                self.show_notification("API cambiada a Gemini")
            else:
                logger.warning("Gemini no configurado")
                self.show_notification("Gemini no configurado")

    def show_notification(self, message):
        """Mostrar notificación en consola"""
        print(f"\n>>> {message}")
        print(f"   API actual: {self.api_choice.upper()}")
        print(f"   Presiona Ctrl+F4 para salir\n")

    def exit_application(self):
        """Salir de la aplicación"""
        logger.info("Cerrando aplicacion...")
        print("\nHasta luego!")
        if self.listener:
            self.listener.stop()
        os._exit(0)

    def run(self):
        """Ejecutar la aplicación"""
        print("Analizador de Texto con IA - Versión Simple")
        print("=" * 50)
        print(f"API configurada: {self.api_choice.upper()}")
        print("\nAtajos disponibles:")
        print("  Ctrl+F1: Analizar texto seleccionado")
        print("  Ctrl+F2: Escribir respuesta en campo activo")
        print("  Ctrl+F3: Cambiar API")
        print("  Ctrl+F6: Parar escritura")
        print("  Ctrl+F7: Cerrar aplicacion")
        print("\nFlujo de trabajo:")
        print("1. Selecciona texto en cualquier aplicacion")
        print("2. Presiona Ctrl+F1 para analizar")
        print("3. Haz clic en el campo donde quieres la respuesta")
        print("4. Presiona Ctrl+F2 para escribir automaticamente")
        print("5. Presiona Ctrl+F6 para parar la escritura si es necesario")
        print("=" * 50)

        try:
            # Iniciar listener de teclado
            self.listener.start()
            self.listener.join()  # Mantener la aplicación ejecutándose
        except KeyboardInterrupt:
            logger.info("Aplicacion interrumpida por el usuario")
            self.exit_application()


def main():
    """Función principal"""
    # Verificar archivo de configuración
    if not os.path.exists(".env"):
        if os.path.exists("config.env.example"):
            print(
                "Por favor copia 'config.env.example' a '.env' y configura tus API keys"
            )
        else:
            print("Por favor crea un archivo '.env' con tus API keys")
        return

    # Iniciar aplicación
    app = TextAnalyzer()
    app.run()


if __name__ == "__main__":
    main()
