import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pyautogui
from PIL import Image, ImageTk
import base64
import io
import os
from dotenv import load_dotenv
import google.generativeai as genai
import requests
import json

# Cargar variables de entorno
load_dotenv()


class ScreenAnalyzer:
    def __init__(self, root):
        self.root = root
        self.root.title("Analizador de Pantalla con IA")
        self.root.geometry("800x600")

        # Variables
        self.screenshot = None
        self.api_choice = tk.StringVar(value=os.getenv("DEFAULT_API", "gemini"))

        # Configurar APIs
        self.setup_apis()

        # Crear interfaz
        self.create_widgets()

    def setup_apis(self):
        """Configurar las APIs de IA"""
        # Configurar Gemini
        gemini_key = os.getenv("GEMINI_API_KEY")
        if gemini_key:
            genai.configure(api_key=gemini_key)
            self.gemini_model = genai.GenerativeModel("gemini-1.5-flash")
        else:
            self.gemini_model = None

        # OpenAI key
        self.openai_key = os.getenv("OPENAI_API_KEY")

    def create_widgets(self):
        """Crear la interfaz de usuario"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configurar grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # Título
        title_label = ttk.Label(
            main_frame, text="Analizador de Pantalla con IA", font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # Selección de API
        ttk.Label(main_frame, text="API de IA:").grid(
            row=1, column=0, sticky=tk.W, pady=5
        )
        api_frame = ttk.Frame(main_frame)
        api_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)

        ttk.Radiobutton(
            api_frame, text="Gemini", variable=self.api_choice, value="gemini"
        ).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Radiobutton(
            api_frame, text="OpenAI", variable=self.api_choice, value="openai"
        ).pack(side=tk.LEFT)

        # Botón para capturar pantalla
        capture_btn = ttk.Button(
            main_frame, text="Capturar Pantalla", command=self.capture_screen
        )
        capture_btn.grid(row=2, column=0, columnspan=3, pady=10)

        # Frame para mostrar imagen
        self.image_frame = ttk.LabelFrame(
            main_frame, text="Captura de Pantalla", padding="5"
        )
        self.image_frame.grid(
            row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10
        )
        self.image_frame.columnconfigure(0, weight=1)
        self.image_frame.rowconfigure(0, weight=1)

        self.image_label = ttk.Label(
            self.image_frame, text="Haz clic en 'Capturar Pantalla' para comenzar"
        )
        self.image_label.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Campo de pregunta
        ttk.Label(main_frame, text="Pregunta sobre la imagen:").grid(
            row=4, column=0, sticky=tk.W, pady=(10, 5)
        )
        self.question_entry = ttk.Entry(main_frame, width=50)
        self.question_entry.grid(row=4, column=1, sticky=(tk.W, tk.E), pady=(10, 5))
        self.question_entry.insert(0, "¿Qué puedes ver en esta imagen?")

        # Botón para analizar
        analyze_btn = ttk.Button(
            main_frame, text="Analizar con IA", command=self.analyze_image
        )
        analyze_btn.grid(row=4, column=2, padx=(10, 0), pady=(10, 5))

        # Área de respuesta
        ttk.Label(main_frame, text="Respuesta de la IA:").grid(
            row=5, column=0, sticky=tk.W, pady=(10, 5)
        )

        self.response_text = tk.Text(main_frame, height=8, wrap=tk.WORD)
        self.response_text.grid(
            row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5
        )

        # Scrollbar para el texto
        scrollbar = ttk.Scrollbar(
            main_frame, orient=tk.VERTICAL, command=self.response_text.yview
        )
        scrollbar.grid(row=6, column=3, sticky=(tk.N, tk.S))
        self.response_text.configure(yscrollcommand=scrollbar.set)

        # Configurar pesos del grid
        main_frame.rowconfigure(3, weight=1)
        main_frame.rowconfigure(6, weight=1)

    def capture_screen(self):
        """Capturar la pantalla completa"""
        try:
            # Ocultar la ventana temporalmente
            self.root.withdraw()

            # Esperar un momento para que la ventana se oculte
            self.root.update()
            self.root.after(500, self._take_screenshot)

        except Exception as e:
            messagebox.showerror("Error", f"Error al capturar pantalla: {str(e)}")
            self.root.deiconify()

    def _take_screenshot(self):
        """Tomar la captura de pantalla"""
        try:
            # Capturar pantalla
            screenshot = pyautogui.screenshot()
            self.screenshot = screenshot

            # Redimensionar imagen para mostrar en la interfaz
            display_size = (400, 300)
            display_image = screenshot.resize(display_size, Image.Resampling.LANCZOS)

            # Convertir para tkinter
            photo = ImageTk.PhotoImage(display_image)

            # Mostrar imagen
            self.image_label.configure(image=photo, text="")
            self.image_label.image = photo  # Mantener referencia

            # Mostrar ventana nuevamente
            self.root.deiconify()

            messagebox.showinfo("Éxito", "Pantalla capturada correctamente")

        except Exception as e:
            messagebox.showerror("Error", f"Error al tomar captura: {str(e)}")
            self.root.deiconify()

    def analyze_image(self):
        """Analizar la imagen con IA"""
        if not self.screenshot:
            messagebox.showwarning("Advertencia", "Primero debes capturar una pantalla")
            return

        question = self.question_entry.get().strip()
        if not question:
            messagebox.showwarning("Advertencia", "Por favor ingresa una pregunta")
            return

        # Mostrar indicador de carga
        self.response_text.delete(1.0, tk.END)
        self.response_text.insert(tk.END, "Analizando imagen... Por favor espera.")
        self.root.update()

        try:
            if self.api_choice.get() == "gemini":
                response = self.analyze_with_gemini(question)
            else:
                response = self.analyze_with_openai(question)

            # Mostrar respuesta
            self.response_text.delete(1.0, tk.END)
            self.response_text.insert(tk.END, response)

        except Exception as e:
            self.response_text.delete(1.0, tk.END)
            self.response_text.insert(tk.END, f"Error: {str(e)}")

    def analyze_with_gemini(self, question):
        """Analizar imagen con Gemini"""
        if not self.gemini_model:
            raise Exception(
                "API key de Gemini no configurada. Por favor configura GEMINI_API_KEY en tu archivo .env"
            )

        # Convertir imagen a bytes
        img_buffer = io.BytesIO()
        self.screenshot.save(img_buffer, format="PNG")
        img_data = img_buffer.getvalue()

        # Crear prompt
        prompt = f"""
        Analiza esta captura de pantalla y responde la siguiente pregunta: {question}
        
        Por favor proporciona una respuesta detallada y útil en español.
        """

        # Generar respuesta
        response = self.gemini_model.generate_content([prompt, img_data])
        return response.text

    def analyze_with_openai(self, question):
        """Analizar imagen con OpenAI"""
        if not self.openai_key:
            raise Exception(
                "API key de OpenAI no configurada. Por favor configura OPENAI_API_KEY en tu archivo .env"
            )

        # Convertir imagen a base64
        img_buffer = io.BytesIO()
        self.screenshot.save(img_buffer, format="PNG")
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode()

        # Preparar datos para la API
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.openai_key}",
        }

        data = {
            "model": "gpt-4-vision-preview",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"Analiza esta captura de pantalla y responde la siguiente pregunta en español: {question}",
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{img_base64}"},
                        },
                    ],
                }
            ],
            "max_tokens": 1000,
        }

        # Hacer petición
        response = requests.post(
            "https://api.openai.com/v1/chat/completions", headers=headers, json=data
        )

        if response.status_code != 200:
            raise Exception(f"Error de API: {response.status_code} - {response.text}")

        result = response.json()
        return result["choices"][0]["message"]["content"]


def main():
    # Verificar que existe archivo de configuración
    if not os.path.exists(".env"):
        if os.path.exists("config.env.example"):
            print(
                "Por favor copia 'config.env.example' a '.env' y configura tus API keys"
            )
        else:
            print("Por favor crea un archivo '.env' con tus API keys")
        return

    root = tk.Tk()
    app = ScreenAnalyzer(root)
    root.mainloop()


if __name__ == "__main__":
    main()

