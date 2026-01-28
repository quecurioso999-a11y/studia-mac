#!/bin/bash

# STUD.I.A ULTIMATE - Instalador de Dependencias para Mac
# ========================================================

echo ""
echo "╔════════════════════════════════════════╗"
echo "║   STUD.I.A ULTIMATE - INSTALADOR       ║"
echo "║   Versión para Mac                     ║"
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
    echo "INSTALACION:"
    echo "  brew install python@3.12"
    echo ""
    read -p "Presiona Enter para salir..."
    exit 1
fi

echo "[OK] Python encontrado: $PYTHON_CMD"
echo ""

# Actualizar pip
echo "Actualizando pip..."
$PYTHON_CMD -m pip install --upgrade pip setuptools wheel -q

# Dependencias basicas
echo ""
echo "════════════════════════════════════════"
echo " Instalando dependencias basicas..."
echo "════════════════════════════════════════"
$PYTHON_CMD -m pip install customtkinter pillow requests edge-tts anthropic httpx -q
echo "[OK] Dependencias basicas instaladas"

# Detectar tipo de Mac (Intel vs Apple Silicon)
echo ""
echo "════════════════════════════════════════"
echo " Detectando hardware..."
echo "════════════════════════════════════════"

ARCH=$(uname -m)
if [[ "$ARCH" == "arm64" ]]; then
    echo "Detectado: Apple Silicon (M1/M2/M3)"
    echo "Instalando PyTorch con soporte MPS..."
    $PYTHON_CMD -m pip install torch torchvision torchaudio -q
else
    echo "Detectado: Intel Mac"
    echo "Instalando PyTorch (CPU)..."
    $PYTHON_CMD -m pip install torch torchvision torchaudio -q
fi
echo "[OK] PyTorch instalado"

# Librerias IA
echo ""
echo "════════════════════════════════════════"
echo " Instalando librerias de IA..."
echo "════════════════════════════════════════"
$PYTHON_CMD -m pip install diffusers transformers accelerate scipy soundfile -q
echo "[OK] Librerias IA instaladas"

# ACE-Step (opcional - puede no funcionar bien en Mac)
echo ""
echo "════════════════════════════════════════"
echo " Instalando ACE-Step (musica con IA)..."
echo " [Nota: Requiere mucha RAM en Mac]"
echo "════════════════════════════════════════"
$PYTHON_CMD -m pip install git+https://github.com/ace-step/ACE-Step.git -q 2>/dev/null
if [ $? -eq 0 ]; then
    echo "[OK] ACE-Step instalado"
else
    echo "[AVISO] ACE-Step no se pudo instalar - el modulo de musica puede no funcionar"
fi

# Verificar
echo ""
echo "════════════════════════════════════════"
echo " Verificando instalacion..."
echo "════════════════════════════════════════"
$PYTHON_CMD -c "
import torch
print(f'PyTorch: {torch.__version__}')
if torch.backends.mps.is_available():
    print('GPU: Apple MPS (Metal) disponible')
elif torch.cuda.is_available():
    print(f'GPU: CUDA {torch.version.cuda}')
else:
    print('GPU: No disponible (modo CPU)')
"

echo ""
echo "╔════════════════════════════════════════╗"
echo "║      INSTALACION COMPLETADA            ║"
echo "╚════════════════════════════════════════╝"
echo ""
echo "NOTAS PARA MAC:"
echo "  - El modulo de Musica/SFX funciona mejor en Mac con Apple Silicon"
echo "  - En Intel Mac, la generacion sera mas lenta (CPU)"
echo "  - Si tienes problemas de memoria, cierra otras apps"
echo ""
echo "Ejecuta ./INICIAR_MAC.sh para abrir STUD.I.A"
echo ""
read -p "Presiona Enter para salir..."
