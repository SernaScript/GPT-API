@echo off
echo ========================================
echo  Analizador de Texto con IA - Ctrl+F
echo ========================================
echo.
echo Esta version usa Ctrl+F1-F4 para
echo evitar conflictos con navegadores.
echo.
echo Atajos:
echo   Ctrl+F1: Analizar texto seleccionado
echo   Ctrl+F2: Copiar ultima respuesta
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
python text_analyzer_ctrl_f.py
echo.
echo Aplicacion cerrada. Presiona cualquier tecla para salir...
pause >nul
