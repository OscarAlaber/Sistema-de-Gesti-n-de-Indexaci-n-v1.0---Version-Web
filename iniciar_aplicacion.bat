@echo off
chcp 65001 > nul
cls
echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║                                                                  ║
echo ║   🚀 SISTEMA DE GESTIÓN DE INDEXACIÓN - GOOGLE SEARCH CONSOLE   ║
echo ║                        Versión Web 1.0                           ║
echo ║                                                                  ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python no está instalado
    echo.
    echo Por favor instala Python desde: https://www.python.org/downloads/
    echo Asegúrate de marcar la opción "Add Python to PATH" durante la instalación
    echo.
    pause
    exit /b 1
)

echo ✅ Python detectado
echo.

REM Verificar si existe el entorno virtual
if not exist "venv" (
    echo 📦 Creando entorno virtual...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ Error creando entorno virtual
        echo.
        pause
        exit /b 1
    )
    echo ✅ Entorno virtual creado
    echo.
)

REM Activar entorno virtual
echo 🔄 Activando entorno virtual...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ❌ Error activando entorno virtual
    echo.
    pause
    exit /b 1
)

REM Instalar/Actualizar dependencias
echo.
echo 📦 Instalando dependencias...
echo    (Esto puede tardar unos minutos la primera vez)
echo.
pip install -r requirements_web.txt --quiet --upgrade
if errorlevel 1 (
    echo ❌ Error instalando dependencias
    echo.
    echo Intenta ejecutar manualmente:
    echo    pip install -r requirements_web.txt
    echo.
    pause
    exit /b 1
)

echo ✅ Dependencias instaladas correctamente
echo.

REM Ejecutar aplicación
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║                                                                  ║
echo ║   🌐 INICIANDO SERVIDOR WEB...                                   ║
echo ║                                                                  ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.
echo 📍 La aplicación estará disponible en:
echo.
echo    👉 http://localhost:5000
echo.
echo 💡 El navegador se abrirá automáticamente en unos segundos...
echo.
echo ⚠️  Para detener el servidor: Presiona Ctrl+C
echo.
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo.

REM Esperar 3 segundos y abrir navegador
timeout /t 3 /nobreak > nul
start http://localhost:5000

REM Ejecutar aplicación Flask
python app.py

echo.
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo.
echo ✅ Servidor detenido
echo.
pause
