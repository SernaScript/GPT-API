"""
Script de prueba para verificar que los atajos de teclado funcionan
"""

import time
from pynput import keyboard
from pynput.keyboard import Key, Listener


class HotkeyTester:
    def __init__(self):
        self.pressed_keys = set()
        self.listener = None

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

        except AttributeError:
            pass

    def check_hotkeys(self):
        """Verificar si se presionó alguna combinación de teclas"""
        # Ctrl+F1: Test 1
        if "ctrl" in self.pressed_keys and "f1" in self.pressed_keys:
            self.pressed_keys.clear()
            print("✅ ¡Ctrl+F1 detectado correctamente!")

        # Ctrl+F2: Test 2
        elif "ctrl" in self.pressed_keys and "f2" in self.pressed_keys:
            self.pressed_keys.clear()
            print("✅ ¡Ctrl+F2 detectado correctamente!")

        # Ctrl+F3: Test 3
        elif "ctrl" in self.pressed_keys and "f3" in self.pressed_keys:
            self.pressed_keys.clear()
            print("✅ ¡Ctrl+F3 detectado correctamente!")

        # Ctrl+F4: Salir
        elif "ctrl" in self.pressed_keys and "f4" in self.pressed_keys:
            self.pressed_keys.clear()
            print("✅ ¡Ctrl+F4 detectado correctamente!")
            print("Saliendo del test...")
            self.exit_test()

    def exit_test(self):
        """Salir del test"""
        if self.listener:
            self.listener.stop()

    def run(self):
        """Ejecutar el test"""
        print("🧪 Test de Atajos de Teclado")
        print("=" * 40)
        print("Presiona las siguientes combinaciones para probar:")
        print("  Ctrl+F1")
        print("  Ctrl+F2")
        print("  Ctrl+F3")
        print("  Ctrl+F4 (para salir)")
        print("=" * 40)
        print("Esperando atajos...")

        # Configurar listener
        self.listener = Listener(
            on_press=self.on_key_press, on_release=self.on_key_release
        )

        try:
            self.listener.start()
            self.listener.join()
        except KeyboardInterrupt:
            print("\nTest interrumpido por el usuario")
            self.exit_test()


if __name__ == "__main__":
    tester = HotkeyTester()
    tester.run()
