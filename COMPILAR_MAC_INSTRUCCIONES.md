# Compilación de STUDIA para Mac

## Resumen
Este documento contiene las instrucciones para compilar STUD.I.A ULTIMATE en Mac cuando David vuelva.

---

## Pre-requisitos en Mac

1. **Python 3.12+** instalado via Homebrew:
   ```bash
   brew install python@3.12
   ```

2. **Permisos de ejecución** para los scripts:
   ```bash
   chmod +x COMPILAR_MAC.sh INICIAR_MAC.sh INSTALAR_DEPENDENCIAS_MAC.sh
   ```

---

## Pasos para Compilar

### 1. Instalar Dependencias
```bash
./INSTALAR_DEPENDENCIAS_MAC.sh
```

### 2. Verificar que funciona sin compilar
```bash
./INICIAR_MAC.sh
```

Si la aplicación abre correctamente, proceder con la compilación.

### 3. Compilar
```bash
./COMPILAR_MAC.sh
```

La compilación tomará 5-15 minutos dependiendo del Mac.

### 4. Resultado
El ejecutable compilado estará en:
```
dist/STUDIA_ULTIMATE/STUDIA_ULTIMATE
```

(En Mac es un ejecutable Unix, no .exe ni .app)

---

## Crear distribución Mac

### Opción A: Carpeta simple
1. Copiar `dist/STUDIA_ULTIMATE` a `DISTRIBUCION/STUDIA_Mac`
2. Comprimir en ZIP:
   ```bash
   cd DISTRIBUCION
   zip -r STUDIA_Mac.zip STUDIA_Mac
   ```

### Opción B: Crear .app (Opcional, más profesional)
Si se quiere crear un .app para Mac:
1. Modificar STUDIA_ULTIMATE.spec para incluir `bundle_identifier`
2. Usar `--osx-bundle-identifier` flag
3. O crear un wrapper .app manualmente

---

## Notas Importantes

### Apple Silicon (M1/M2/M3/M4)
- La compilación en un Mac con Apple Silicon creará binarios ARM64
- Funciona con Rosetta en Macs Intel pero es mejor compilar nativo
- PyTorch usa Metal Performance Shaders (MPS) para GPU

### Intel Mac
- Compilar en Intel Mac para máxima compatibilidad
- Los binarios Intel funcionan en todos los Macs (con Rosetta en Apple Silicon)

### Dependencias Específicas de Mac
- `imageio-ffmpeg` puede necesitar ffmpeg instalado: `brew install ffmpeg`
- Kokoro TTS y otros modelos de audio funcionan bien en Mac
- Chrome/Selenium pueden necesitar ChromeDriver para Mac

---

## Archivos Relevantes

- `COMPILAR_MAC.sh` - Script de compilación
- `INICIAR_MAC.sh` - Script para ejecutar sin compilar
- `INSTALAR_DEPENDENCIAS_MAC.sh` - Instalador de dependencias
- `STUDIA_ULTIMATE.spec` - Configuración de PyInstaller (compartida Win/Mac)

---

## Troubleshooting

### Error: "Python no encontrado"
```bash
brew install python@3.12
echo 'export PATH="/opt/homebrew/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

### Error: "Permission denied"
```bash
chmod +x *.sh
```

### Error: Módulos no encontrados
```bash
pip3 install --upgrade pip
pip3 install pyinstaller
./INSTALAR_DEPENDENCIAS_MAC.sh
```

### Error: PyInstaller falla
- Verificar espacio en disco (mínimo 10GB libres)
- Cerrar otras aplicaciones pesadas
- Ejecutar: `pip3 install --upgrade pyinstaller`

---

## Fecha de este documento
27 de enero de 2026

## Último Windows compilado
27 de enero de 2026 - Versión con módulos actualizados (audio.py, music.py, prompts_sora.py, prompts_veo.py, prompts_video.py)
