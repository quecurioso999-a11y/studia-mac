#!/bin/bash

# STUD.I.A ULTIMATE - Iniciador para Mac
# =========================================

echo ""
echo "╔════════════════════════════════════════╗"
echo "║      STUD.I.A ULTIMATE v2.0            ║"
echo "╚════════════════════════════════════════╝"
echo ""

# Buscar Python 3.12
PYTHON_CMD=""

if command -v python3.12 &> /dev/null; then
    PYTHON_CMD="python3.12"
elif command -v python3 &> /dev/null; then
    PY_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
    if [[ "$PY_VERSION" == "3.12" ]]; then
        PYTHON_CMD="python3"
    fi
fi

if [ -z "$PYTHON_CMD" ]; then
    echo "╔════════════════════════════════════════╗"
    echo "║  PYTHON 3.12 NO ENCONTRADO             ║"
    echo "╚════════════════════════════════════════╝"
    echo ""
    echo "STUD.I.A requiere Python 3.12 para funcionar."
    echo ""
    echo "INSTALACION EN MAC:"
    echo "  1. Instala Homebrew si no lo tienes:"
    echo "     /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
    echo ""
    echo "  2. Instala Python 3.12:"
    echo "     brew install python@3.12"
    echo ""
    echo "  3. Ejecuta este script de nuevo"
    echo ""
    read -p "Presiona Enter para salir..."
    exit 1
fi

echo "[OK] Python encontrado: $PYTHON_CMD"
$PYTHON_CMD --version
echo ""

echo "Iniciando STUD.I.A..."
cd "$(dirname "$0")"
$PYTHON_CMD run_modern.py

if [ $? -ne 0 ]; then
    echo ""
    echo "[!] El programa se cerró con errores."
    echo "    Revisa si faltan dependencias."
    echo ""
    read -p "Presiona Enter para salir..."
fi
