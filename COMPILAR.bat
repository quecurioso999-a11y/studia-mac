@echo off
title COMPILAR STUD.I.A ULTIMATE v2.0

echo.
echo ========================================
echo    COMPILADOR STUD.I.A ULTIMATE v2.0
echo ========================================
echo.

set "PYTHON_CMD="

where python >nul 2>&1
if %errorlevel%==0 (
    set "PYTHON_CMD=python"
    goto encontrado
)

where python3 >nul 2>&1
if %errorlevel%==0 (
    set "PYTHON_CMD=python3"
    goto encontrado
)

echo [ERROR] Python no encontrado
echo Instala Python desde: https://python.org
pause
exit /b 1

:encontrado
echo [INFO] Usando Python:
"%PYTHON_CMD%" --version
echo.

echo [1/5] Instalando dependencias de compilacion...
"%PYTHON_CMD%" -m pip install --upgrade pip --quiet
"%PYTHON_CMD%" -m pip install pyinstaller --quiet
"%PYTHON_CMD%" -m pip install customtkinter pillow requests anthropic edge-tts pyperclip --quiet
echo       OK
echo.

echo [2/5] Verificando sintaxis...
"%PYTHON_CMD%" -m py_compile run_modern.py
if %errorlevel% neq 0 (
    echo [ERROR] Error en run_modern.py
    pause
    exit /b 1
)
echo       run_modern.py - OK

"%PYTHON_CMD%" -m py_compile launcher_modern.py
if %errorlevel% neq 0 (
    echo [ERROR] Error en launcher_modern.py
    pause
    exit /b 1
)
echo       launcher_modern.py - OK

"%PYTHON_CMD%" -m py_compile license.py
if %errorlevel% neq 0 (
    echo [ERROR] Error en license.py
    pause
    exit /b 1
)
echo       license.py - OK
echo.

echo [3/5] Limpiando builds anteriores...
if exist "dist" rmdir /s /q dist
if exist "build" rmdir /s /q build
echo       OK
echo.

echo [4/5] Limpiando cache de Python...
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
del /s /q *.pyc >nul 2>&1
echo       OK
echo.

echo [5/5] Compilando a EXE...
echo       Esto puede tardar 5-15 minutos...
echo.

"%PYTHON_CMD%" -m PyInstaller ^
    --noconfirm ^
    --onedir ^
    --windowed ^
    --name "STUDIA_ULTIMATE" ^
    --add-data "modules;modules" ^
    --add-data "shared;shared" ^
    --add-data "chrome;chrome" ^
    --hidden-import=customtkinter ^
    --hidden-import=PIL ^
    --hidden-import=PIL._tkinter_finder ^
    --hidden-import=PIL.Image ^
    --hidden-import=PIL.ImageTk ^
    --hidden-import=requests ^
    --hidden-import=anthropic ^
    --hidden-import=edge_tts ^
    --hidden-import=pyperclip ^
    --hidden-import=tkinter ^
    --hidden-import=tkinter.ttk ^
    --hidden-import=tkinter.filedialog ^
    --hidden-import=tkinter.messagebox ^
    --hidden-import=tkinter.scrolledtext ^
    --hidden-import=json ^
    --hidden-import=hashlib ^
    --hidden-import=uuid ^
    --hidden-import=threading ^
    --hidden-import=subprocess ^
    --hidden-import=webbrowser ^
    --hidden-import=pathlib ^
    --collect-all PIL ^
    --collect-all customtkinter ^
    run_modern.py

if %errorlevel% neq 0 (
    echo.
    echo ========================================
    echo    [ERROR] La compilacion fallo
    echo ========================================
    pause
    exit /b 1
)

echo.
echo ========================================
echo    COMPILACION EXITOSA!
echo ========================================
echo.
echo El programa esta en:
echo   dist\STUDIA_ULTIMATE\STUDIA_ULTIMATE.exe
echo.
echo PASOS PARA DISTRIBUIR:
echo 1. Verifica que funciona el .exe
echo 2. Comprime la carpeta STUDIA_ULTIMATE en ZIP
echo 3. Ese ZIP es para tus clientes
echo.
pause
