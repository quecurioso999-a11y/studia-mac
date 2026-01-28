#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para preparar STUDIA para distribución a clientes.
Crea carpetas limpias para Windows y Mac sin datos personales.
"""

import shutil
import json
from pathlib import Path

def main():
    print()
    print("=" * 60)
    print("   PREPARAR STUDIA PARA DISTRIBUCION A CLIENTES")
    print("=" * 60)
    print()

    # Rutas
    src_dir = Path(__file__).parent
    dist_dir = src_dir / "DISTRIBUCION"
    win_dir = dist_dir / "STUDIA_Windows"
    mac_dir = dist_dir / "STUDIA_Mac"

    # 1. Limpiar distribuciones anteriores
    print("[1/8] Limpiando distribuciones anteriores...")
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    dist_dir.mkdir()
    win_dir.mkdir()
    mac_dir.mkdir()
    print("      OK")
    print()

    # 2. Copiar archivos Windows
    print("[2/8] Copiando archivos base a Windows...")

    # Carpetas principales
    shutil.copytree(src_dir / "modules", win_dir / "modules")
    shutil.copytree(src_dir / "shared", win_dir / "shared")
    if (src_dir / "chrome").exists():
        shutil.copytree(src_dir / "chrome", win_dir / "chrome")

    # Archivos Python
    shutil.copy2(src_dir / "run_modern.py", win_dir)
    shutil.copy2(src_dir / "launcher_modern.py", win_dir)
    shutil.copy2(src_dir / "license.py", win_dir)

    # Scripts Windows
    shutil.copy2(src_dir / "INICIAR.bat", win_dir)
    shutil.copy2(src_dir / "INSTALAR_DEPENDENCIAS.bat", win_dir)
    if (src_dir / "INSTALAR_IA_LOCAL.bat").exists():
        shutil.copy2(src_dir / "INSTALAR_IA_LOCAL.bat", win_dir)
    if (src_dir / "COMPILAR.bat").exists():
        shutil.copy2(src_dir / "COMPILAR.bat", win_dir)

    # Documentacion
    shutil.copy2(src_dir / "README.md", win_dir)
    if (src_dir / "INSTALACION.txt").exists():
        shutil.copy2(src_dir / "INSTALACION.txt", win_dir)
    if (src_dir / "INSTRUCCIONES_QWEN3_TTS.md").exists():
        shutil.copy2(src_dir / "INSTRUCCIONES_QWEN3_TTS.md", win_dir)
    print("      OK")
    print()

    # 3. Copiar archivos Mac
    print("[3/8] Copiando archivos base a Mac...")

    # Carpetas principales (sin chrome en Mac)
    shutil.copytree(src_dir / "modules", mac_dir / "modules")
    shutil.copytree(src_dir / "shared", mac_dir / "shared")

    # Archivos Python
    shutil.copy2(src_dir / "run_modern.py", mac_dir)
    shutil.copy2(src_dir / "launcher_modern.py", mac_dir)
    shutil.copy2(src_dir / "license.py", mac_dir)

    # Scripts Mac
    if (src_dir / "INICIAR_MAC.sh").exists():
        shutil.copy2(src_dir / "INICIAR_MAC.sh", mac_dir)
    if (src_dir / "INSTALAR_DEPENDENCIAS_MAC.sh").exists():
        shutil.copy2(src_dir / "INSTALAR_DEPENDENCIAS_MAC.sh", mac_dir)
    if (src_dir / "COMPILAR_MAC.sh").exists():
        shutil.copy2(src_dir / "COMPILAR_MAC.sh", mac_dir)

    # Documentacion
    shutil.copy2(src_dir / "README.md", mac_dir)
    if (src_dir / "INSTALACION.txt").exists():
        shutil.copy2(src_dir / "INSTALACION.txt", mac_dir)
    if (src_dir / "INSTRUCCIONES_QWEN3_TTS.md").exists():
        shutil.copy2(src_dir / "INSTRUCCIONES_QWEN3_TTS.md", mac_dir)
    print("      OK")
    print()

    # 4. Limpiar cache y temporales
    print("[4/8] Limpiando archivos temporales y cache...")
    for target_dir in [win_dir, mac_dir]:
        # Eliminar __pycache__
        for pycache in target_dir.rglob("__pycache__"):
            shutil.rmtree(pycache)
        # Eliminar .pyc
        for pyc in target_dir.rglob("*.pyc"):
            pyc.unlink()
        # Eliminar .log
        for log in target_dir.rglob("*.log"):
            log.unlink()
    print("      OK")
    print()

    # 5. Crear carpeta logs vacía
    print("[5/8] Creando carpeta logs vacia...")
    (win_dir / "logs").mkdir(exist_ok=True)
    (mac_dir / "logs").mkdir(exist_ok=True)
    print("      OK")
    print()

    # 6. Limpiar configuración de guiones
    print("[6/8] Limpiando configuracion de guiones (datos personales)...")
    clean_config = {
        "objetivo": "VIRALIZAR - Maximo alcance",
        "plataforma": "YouTube Short",
        "duracion": "Short 2 Min",
        "tono": "Energetico",
        "nicho": "Entretenimiento",
        "audiencia": "General",
        "idea": ""
    }

    for target_dir in [win_dir, mac_dir]:
        config_path = target_dir / "modules" / "guiones_config.json"
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(clean_config, f, indent=2, ensure_ascii=False)
    print("      OK")
    print()

    # 7. Verificar archivos sensibles
    print("[7/8] Verificando que no hay archivos sensibles...")
    for target_dir in [win_dir, mac_dir]:
        # Eliminar wavs de prueba
        for wav in target_dir.glob("*.wav"):
            wav.unlink()
        # Eliminar specs de PyInstaller
        for spec in target_dir.glob("*.spec"):
            spec.unlink()
    print("      OK")
    print()

    # 8. Verificación final
    print("[8/8] Verificacion final...")
    print()
    print("  Archivos en STUDIA_Windows:")
    for item in sorted(win_dir.iterdir()):
        print(f"    - {item.name}")
    print()
    print("  Archivos en STUDIA_Mac:")
    for item in sorted(mac_dir.iterdir()):
        print(f"    - {item.name}")
    print()

    print("=" * 60)
    print("              DISTRIBUCION LISTA")
    print("=" * 60)
    print()
    print(f"Carpetas creadas en: {dist_dir}")
    print()
    print("  - STUDIA_Windows : Para clientes con Windows")
    print("  - STUDIA_Mac     : Para clientes con Mac")
    print()
    print("SIGUIENTE PASO:")
    print("  1. Revisa que todo este correcto")
    print("  2. Comprime cada carpeta en ZIP")
    print("  3. Envia a tus clientes")
    print()
    print("NOTA: La configuracion de API keys NO se incluye.")
    print("      El cliente debera configurar sus propias keys en Ajustes.")
    print()

    # Crear ZIPs automáticamente
    print("Creando archivos ZIP...")

    import zipfile

    def zipdir(path, ziph):
        """Añade una carpeta completa a un archivo ZIP."""
        for root, dirs, files in path.walk():
            for file in files:
                file_path = root / file
                arcname = path.name / file_path.relative_to(path)
                ziph.write(file_path, arcname)

    # ZIP Windows
    win_zip = dist_dir / "STUDIA_Windows.zip"
    with zipfile.ZipFile(win_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipdir(win_dir, zipf)
    print(f"  - {win_zip.name}: {win_zip.stat().st_size / (1024*1024):.1f} MB")

    # ZIP Mac
    mac_zip = dist_dir / "STUDIA_Mac.zip"
    with zipfile.ZipFile(mac_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipdir(mac_dir, zipf)
    print(f"  - {mac_zip.name}: {mac_zip.stat().st_size / (1024*1024):.1f} MB")

    print()
    print("ZIPs listos para enviar a clientes!")
    print()

if __name__ == "__main__":
    main()
