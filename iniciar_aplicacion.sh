#!/bin/bash

clear
echo ""
echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║                                                                  ║"
echo "║   🚀 SISTEMA DE GESTIÓN DE INDEXACIÓN - GOOGLE SEARCH CONSOLE   ║"
echo "║                        Versión Web 1.0                           ║"
echo "║                                                                  ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

# Verificar si Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ ERROR: Python 3 no está instalado"
    echo ""
    echo "Por favor instala Python 3:"
    echo "  - Ubuntu/Debian: sudo apt-get install python3 python3-pip python3-venv"
    echo "  - macOS: brew install python3"
    echo ""
    exit 1
fi

echo "✅ Python detectado: $(python3 --version)"
echo ""

# Crear entorno virtual si no existe
if [ ! -d "venv" ]; then
    echo "📦 Creando entorno virtual..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Error creando entorno virtual"
        exit 1
    fi
    echo "✅ Entorno virtual creado"
    echo ""
fi

# Activar entorno virtual
echo "🔄 Activando entorno virtual..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "❌ Error activando entorno virtual"
    exit 1
fi

# Instalar dependencias
echo ""
echo "📦 Instalando dependencias..."
echo "   (Esto puede tardar unos minutos la primera vez)"
echo ""
pip install -r requirements_web.txt --quiet --upgrade
if [ $? -ne 0 ]; then
    echo "❌ Error instalando dependencias"
    echo ""
    echo "Intenta ejecutar manualmente:"
    echo "   pip install -r requirements_web.txt"
    echo ""
    exit 1
fi

echo "✅ Dependencias instaladas correctamente"
echo ""

# Ejecutar aplicación
echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║                                                                  ║"
echo "║   🌐 INICIANDO SERVIDOR WEB...                                   ║"
echo "║                                                                  ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""
echo "📍 La aplicación estará disponible en:"
echo ""
echo "   👉 http://localhost:5000"
echo ""
echo "💡 Abre tu navegador en esa dirección"
echo ""
echo "⚠️  Para detener el servidor: Presiona Ctrl+C"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Abrir navegador en segundo plano (si es posible)
sleep 2
if command -v xdg-open &> /dev/null; then
    xdg-open http://localhost:5000 &> /dev/null &
elif command -v open &> /dev/null; then
    open http://localhost:5000 &> /dev/null &
fi

# Ejecutar aplicación Flask
python3 app.py

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "✅ Servidor detenido"
echo ""
