"""
Script para probar el modelo específico que vamos a usar
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai

# Cargar variables de entorno
load_dotenv()


def test_specific_model():
    """Probar el modelo específico que vamos a usar"""
    gemini_key = os.getenv("GEMINI_API_KEY")

    if not gemini_key:
        print("❌ No se encontró GEMINI_API_KEY en el archivo .env")
        return

    try:
        # Configurar Gemini
        genai.configure(api_key=gemini_key)

        # Probar el modelo específico
        model_name = "gemini-2.0-flash-001"
        print(f"🧪 Probando modelo: {model_name}")
        print("=" * 50)

        model = genai.GenerativeModel(model_name)
        response = model.generate_content(
            "Hola, ¿funcionas correctamente? Responde en español."
        )

        print(f"✅ {model_name}: FUNCIONA PERFECTAMENTE")
        print(f"📝 Respuesta: {response.text}")
        print()
        print("🎉 ¡El modelo está listo para usar!")

    except Exception as e:
        print(f"❌ Error: {e}")
        print()
        print("💡 Probando modelo alternativo...")

        # Probar modelo alternativo
        try:
            model_name = "gemini-2.0-flash"
            print(f"🧪 Probando modelo alternativo: {model_name}")
            print("=" * 50)

            model = genai.GenerativeModel(model_name)
            response = model.generate_content(
                "Hola, ¿funcionas correctamente? Responde en español."
            )

            print(f"✅ {model_name}: FUNCIONA PERFECTAMENTE")
            print(f"📝 Respuesta: {response.text}")
            print()
            print("🎉 ¡El modelo alternativo está listo para usar!")

        except Exception as e2:
            print(f"❌ Error con modelo alternativo: {e2}")


if __name__ == "__main__":
    test_specific_model()
