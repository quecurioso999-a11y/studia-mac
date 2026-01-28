@echo off
chcp 65001 >nul
title STUD.I.A ULTIMATE v2.0
cd /d "%~dp0"

:: Añadir FFmpeg al PATH si existe
if exist "C:\ffmpeg\ffmpeg-master-latest-win64-gpl\bin" (
    set "PATH=C:\ffmpeg\ffmpeg-master-latest-win64-gpl\bin;%PATH%"
)
if exist "%~dp0ffmpeg\bin" (
    set "PATH=%~dp0ffmpeg\bin;%PATH%"
)

echo.
echo ╔════════════════════════════════════════╗
echo ║      STUD.I.A ULTIMATE v2.0            ║
echo ╚════════════════════════════════════════╝
echo.

:: Intentar Python 3.12 con py launcher
py -3.12 --version >nul 2>&1
if %errorlevel%==0 (
    echo [OK] Python 3.12 encontrado
    echo.
    echo Iniciando STUD.I.A...
    py -3.12 run_modern.py
    goto fin
)

:: Buscar Python 3.12 en ubicaciones comunes
set "PY="

if exist "%LocalAppData%\Programs\Python\Python312\python.exe" (
    set "PY=%LocalAppData%\Programs\Python\Python312\python.exe"
    goto ejecutar
)

if exist "C:\Python312\python.exe" (
    set "PY=C:\Python312\python.exe"
    goto ejecutar
)

if exist "C:\Program Files\Python312\python.exe" (
    set "PY=C:\Program Files\Python312\python.exe"
    goto ejecutar
)

:: No encontrado - mostrar instrucciones
echo.
echo ╔════════════════════════════════════════╗
echo ║  PYTHON 3.12 NO ENCONTRADO             ║
echo ╚════════════════════════════════════════╝
echo.
echo STUD.I.A requiere Python 3.12 para funcionar.
echo.
echo PASOS:
echo   1. Descarga Python 3.12 de: python.org/downloads
echo   2. Durante la instalacion, MARCA:
echo      [X] Add Python to PATH
echo   3. Reinicia este archivo
echo.
pause
exit /b 1

:ejecutar
echo [OK] Python 3.12 encontrado: %PY%
echo.
echo Iniciando STUD.I.A...
"%PY%" run_modern.py

:fin
if %errorlevel% neq 0 (
    echo.
    echo [!] El programa se cerro con errores.
    echo     Revisa si faltan dependencias.
    echo.
    pause
)
