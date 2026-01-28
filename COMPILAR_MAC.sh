#!/bin/bash

# STUD.I.A ULTIMATE - Compilador para Mac
# =========================================

echo ""
echo "========================================"
echo "   COMPILADOR STUD.I.A ULTIMATE v2.0"
echo "   Version para Mac"
echo "========================================"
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
    echo "[ERROR] Python 3.12 no encontrado"
    echo ""
    echo "Instala Python 3.12:"
    echo "  brew install python@3.12"
    echo ""
    exit 1
fi

echo "[INFO] Usando Python: $PYTHON_CMD"
$PYTHON_CMD --version
echo ""

# Ir al directorio del script
cd "$(dirname "$0")"

echo "[1/5] Instalando dependencias de compilacion..."
$PYTHON_CMD -m pip install --upgrade pip -q
$PYTHON_CMD -m pip install pyinstaller -q
$PYTHON_CMD -m pip install customtkinter pillow requests anthropic edge-tts pyperclip httpx -q
echo "      OK"
echo ""

echo "[2/5] Verificando sintaxis..."
$PYTHON_CMD -m py_compile run_modern.py
if [ $? -ne 0 ]; then
    echo "[ERROR] Error en run_modern.py"
    exit 1
fi
echo "      run_modern.py - OK"

$PYTHON_CMD -m py_compile launcher_modern.py
if [ $? -ne 0 ]; then
    echo "[ERROR] Error en launcher_modern.py"
    exit 1
fi
echo "      launcher_modern.py - OK"

$PYTHON_CMD -m py_compile license.py
if [ $? -ne 0 ]; then
    echo "[ERROR] Error en license.py"
    exit 1
fi
echo "      license.py - OK"
echo ""

echo "[3/5] Limpiando builds anteriores..."
rm -rf dist build
echo "      OK"
echo ""

echo "[4/5] Limpiando cache de Python..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find . -name "*.pyc" -delete 2>/dev/null
echo "      OK"
echo ""

echo "[5/5] Compilando a .app..."
echo "      Esto puede tardar 5-15 minutos..."
echo ""

$PYTHON_CMD -m PyInstaller \
    --noconfirm \
    --onedir \
    --windowed \
    --name "STUDIA_ULTIMATE" \
    --add-data "modules:modules" \
    --add-data "shared:shared" \
    --hidden-import=customtkinter \
    --hidden-import=PIL \
    --hidden-import=PIL._tkinter_finder \
    --hidden-import=PIL.Image \
    --hidden-import=PIL.ImageTk \
    --hidden-import=requests \
    --hidden-import=anthropic \
    --hidden-import=edge_tts \
    --hidden-import=pyperclip \
    --hidden-import=tkinter \
    --hidden-import=tkinter.ttk \
    --hidden-import=tkinter.filedialog \
    --hidden-import=tkinter.messagebox \
    --hidden-import=json \
    --hidden-import=hashlib \
    --hidden-import=uuid \
    --hidden-import=threading \
    --hidden-import=subprocess \
    --hidden-import=webbrowser \
    --hidden-import=pathlib \
    --collect-all PIL \
    --collect-all customtkinter \
    --osx-bundle-identifier "com.studia.ultimate" \
    run_modern.py

if [ $? -ne 0 ]; then
    echo ""
    echo "========================================"
    echo "   [ERROR] La compilacion fallo"
    echo "========================================"
    exit 1
fi

echo ""
echo "========================================"
echo "   COMPILACION EXITOSA!"
echo "========================================"
echo ""
echo "La aplicacion esta en:"
echo "  dist/STUDIA_ULTIMATE.app"
echo ""
echo "PASOS PARA DISTRIBUIR:"
echo "1. Verifica que funciona la .app"
echo "2. Comprime la carpeta en ZIP:"
echo "   cd dist && zip -r STUDIA_Mac.zip STUDIA_ULTIMATE.app"
echo "3. Ese ZIP es para tus clientes Mac"
echo ""
