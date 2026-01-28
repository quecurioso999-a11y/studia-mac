@echo off
chcp 65001 >nul
title STUD.I.A - Instalador Automatico
cd /d "%~dp0"

echo.
echo ╔════════════════════════════════════════╗
echo ║   STUD.I.A ULTIMATE - INSTALADOR       ║
echo ║   Deteccion automatica de GPU          ║
echo ╚════════════════════════════════════════╝
echo.

:: Buscar Python 3.12
set "PY="

py -3.12 --version >nul 2>&1
if %errorlevel%==0 (
    set "PY=py -3.12"
    goto check_python
)

if exist "%LocalAppData%\Programs\Python\Python312\python.exe" (
    set "PY=%LocalAppData%\Programs\Python\Python312\python.exe"
    goto check_python
)

if exist "C:\Python312\python.exe" (
    set "PY=C:\Python312\python.exe"
    goto check_python
)

echo ╔════════════════════════════════════════╗
echo ║  PYTHON 3.12 NO ENCONTRADO             ║
echo ╚════════════════════════════════════════╝
echo.
echo PASOS:
echo   1. Descarga Python 3.12 de: python.org/downloads
echo   2. IMPORTANTE: Marca [X] Add Python to PATH
echo   3. Reinicia este instalador
echo.
pause
exit /b 1

:check_python
echo [OK] Python encontrado: %PY%
echo.

:: Actualizar pip
echo Actualizando pip...
%PY% -m pip install --upgrade pip setuptools wheel -q

:: Dependencias basicas
echo.
echo ════════════════════════════════════════
echo  Instalando dependencias basicas...
echo ════════════════════════════════════════
%PY% -m pip install customtkinter pillow requests edge-tts anthropic httpx -q
echo [OK] Dependencias basicas instaladas

:: Detectar GPU y instalar PyTorch correcto
echo.
echo ════════════════════════════════════════
echo  Detectando GPU...
echo ════════════════════════════════════════

:: Crear script de deteccion
echo import subprocess > "%TEMP%\detect_gpu.py"
echo import sys >> "%TEMP%\detect_gpu.py"
echo try: >> "%TEMP%\detect_gpu.py"
echo     result = subprocess.run(['nvidia-smi', '--query-gpu=name,compute_cap', '--format=csv,noheader'], capture_output=True, text=True, timeout=10) >> "%TEMP%\detect_gpu.py"
echo     if result.returncode == 0: >> "%TEMP%\detect_gpu.py"
echo         gpu_info = result.stdout.strip() >> "%TEMP%\detect_gpu.py"
echo         print(f'GPU: {gpu_info}') >> "%TEMP%\detect_gpu.py"
echo         cc = gpu_info.split(',')[1].strip() if ',' in gpu_info else '0.0' >> "%TEMP%\detect_gpu.py"
echo         major = int(cc.split('.')[0]) >> "%TEMP%\detect_gpu.py"
echo         if major ^>= 12: >> "%TEMP%\detect_gpu.py"
echo             print('CUDA_VERSION=cu128') >> "%TEMP%\detect_gpu.py"
echo         elif major ^>= 8: >> "%TEMP%\detect_gpu.py"
echo             print('CUDA_VERSION=cu121') >> "%TEMP%\detect_gpu.py"
echo         else: >> "%TEMP%\detect_gpu.py"
echo             print('CUDA_VERSION=cu118') >> "%TEMP%\detect_gpu.py"
echo     else: >> "%TEMP%\detect_gpu.py"
echo         print('GPU: No NVIDIA detectada') >> "%TEMP%\detect_gpu.py"
echo         print('CUDA_VERSION=cpu') >> "%TEMP%\detect_gpu.py"
echo except Exception as e: >> "%TEMP%\detect_gpu.py"
echo     print(f'GPU: Error - {e}') >> "%TEMP%\detect_gpu.py"
echo     print('CUDA_VERSION=cpu') >> "%TEMP%\detect_gpu.py"

:: Ejecutar deteccion
for /f "tokens=*" %%i in ('%PY% "%TEMP%\detect_gpu.py" 2^>nul ^| findstr "GPU:"') do echo %%i
for /f "tokens=2 delims==" %%i in ('%PY% "%TEMP%\detect_gpu.py" 2^>nul ^| findstr "CUDA_VERSION="') do set "CUDA_VER=%%i"

if "%CUDA_VER%"=="" set "CUDA_VER=cpu"

echo Instalando PyTorch para: %CUDA_VER%
echo.

:: Instalar PyTorch segun GPU
if "%CUDA_VER%"=="cu128" (
    echo ════════════════════════════════════════
    echo  GPU Blackwell/5000 detectada - CUDA 12.8
    echo  [Descargando ~3GB, puede tardar]
    echo ════════════════════════════════════════
    %PY% -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128 -q
) else if "%CUDA_VER%"=="cu121" (
    echo ════════════════════════════════════════
    echo  GPU RTX 30/40 detectada - CUDA 12.1
    echo  [Descargando ~2.5GB, puede tardar]
    echo ════════════════════════════════════════
    %PY% -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121 -q
) else if "%CUDA_VER%"=="cu118" (
    echo ════════════════════════════════════════
    echo  GPU antigua detectada - CUDA 11.8
    echo  [Descargando ~2.5GB, puede tardar]
    echo ════════════════════════════════════════
    %PY% -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118 -q
) else (
    echo ════════════════════════════════════════
    echo  Sin GPU NVIDIA - Instalando CPU only
    echo ════════════════════════════════════════
    %PY% -m pip install torch torchvision torchaudio -q
)

echo [OK] PyTorch instalado

:: Librerias IA
echo.
echo ════════════════════════════════════════
echo  Instalando librerias de IA...
echo ════════════════════════════════════════
%PY% -m pip install diffusers transformers accelerate scipy soundfile -q
echo [OK] Librerias IA instaladas

:: ACE-Step deshabilitado (requiere configuración adicional)
echo.
echo ════════════════════════════════════════
echo  [INFO] Generacion local de musica DESHABILITADA
echo  Usa APIs externas: Suno, Udio, Stable Audio
echo ════════════════════════════════════════

:: Verificar
echo.
echo ════════════════════════════════════════
echo  Verificando instalacion...
echo ════════════════════════════════════════
%PY% -c "import torch; print('PyTorch:', torch.__version__); print('CUDA disponible:', 'SI' if torch.cuda.is_available() else 'NO (CPU mode)'); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'Ninguna')"

echo.
echo ╔════════════════════════════════════════╗
echo ║      INSTALACION COMPLETADA            ║
echo ╚════════════════════════════════════════╝
echo.
echo Ejecuta INICIAR.bat para abrir STUD.I.A
echo.
pause
