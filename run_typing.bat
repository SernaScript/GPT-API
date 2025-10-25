@echo off
echo ========================================
echo  Analizador de Texto con IA - Modo Escritura
echo ========================================
echo.
echo Esta version escribe las respuestas directamente
echo en el campo de texto donde tienes el cursor.
echo.
echo Flujo de trabajo:
echo   1. Selecciona texto en cualquier aplicacion
echo   2. Presiona Ctrl+F1 para analizar
echo   3. Haz clic en el campo donde quieres la respuesta
echo   4. Presiona Ctrl+F2 para escribir automaticamente
echo.
echo Atajos:
echo   Ctrl+F1: Analizar texto seleccionado
echo   Ctrl+F2: Escribir respuesta en campo activo
echo   Ctrl+F3: Cambiar API
echo   Ctrl+F4: Salir
echo.
echo IMPORTANTE: Ejecuta como administrador para
echo que los atajos globales funcionen correctamente.
echo.
echo Presiona cualquier tecla para continuar...
pause >nul
echo.
echo Iniciando aplicacion...
python text_analyzer_typing.py
echo.
echo Aplicacion cerrada. Presiona cualquier tecla para salir...
pause >nul
