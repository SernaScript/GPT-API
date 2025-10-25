"""
Script para probar qué modelos de Gemini están disponibles
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai

# Cargar variables de entorno
load_dotenv()


def test_gemini_models():
    """Probar modelos disponibles de Gemini"""
    gemini_key = os.getenv("GEMINI_API_KEY")

    if not gemini_key:
        print("❌ No se encontró GEMINI_API_KEY en el archivo .env")
        return

    try:
        # Configurar Gemini
        genai.configure(api_key=gemini_key)

        # Listar modelos disponibles
        print("🔍 Modelos disponibles de Gemini:")
        print("=" * 50)

        models = genai.list_models()
        for model in models:
            if "generateContent" in model.supported_generation_methods:
                print(f"✅ {model.name}")
                print(f"   Display Name: {model.display_name}")
                print(f"   Description: {model.description}")
                print()

        # Probar modelos comunes
        test_models = [
            "gemini-pro",
            "gemini-1.5-pro",
            "gemini-1.5-flash",
            "gemini-1.0-pro",
        ]

        print("🧪 Probando modelos específicos:")
        print("=" * 50)

        for model_name in test_models:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content("Hola, ¿funcionas?")
                print(f"✅ {model_name}: FUNCIONA")
                print(f"   Respuesta: {response.text[:50]}...")
                print()
            except Exception as e:
                print(f"❌ {model_name}: NO FUNCIONA")
                print(f"   Error: {str(e)[:100]}...")
                print()

    except Exception as e:
        print(f"❌ Error general: {e}")


if __name__ == "__main__":
    test_gemini_models()
