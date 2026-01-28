"""
STUD.I.A - Sistema de Logging Centralizado
"""

import logging
import os
from pathlib import Path
from logging.handlers import RotatingFileHandler
from datetime import datetime

# Directorio de logs
LOGS_DIR = Path.home() / ".studia" / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Configuración global
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
MAX_LOG_SIZE = 5 * 1024 * 1024  # 5 MB
BACKUP_COUNT = 3

# Logger raíz configurado
_root_configured = False


def _configure_root_logger():
    """Configura el logger raíz una sola vez."""
    global _root_configured
    if _root_configured:
        return

    # Logger raíz
    root_logger = logging.getLogger("studia")
    root_logger.setLevel(logging.DEBUG)

    # Handler para archivo con rotación
    log_file = LOGS_DIR / f"studia_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=MAX_LOG_SIZE,
        backupCount=BACKUP_COUNT,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT, LOG_DATE_FORMAT))

    # Handler para consola (solo WARNING y superior)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    _root_configured = True
    root_logger.info("=" * 60)
    root_logger.info("STUD.I.A iniciado")
    root_logger.info("=" * 60)


def get_logger(name: str) -> logging.Logger:
    """
    Obtiene un logger para un módulo específico.

    Args:
        name: Nombre del módulo (ej: "guiones", "audio", "video")

    Returns:
        Logger configurado para el módulo

    Ejemplo:
        logger = get_logger("guiones")
        logger.info("Generando guion...")
        logger.error("Error al conectar con API")
    """
    _configure_root_logger()
    return logging.getLogger(f"studia.{name}")


def log_exception(logger: logging.Logger, e: Exception, context: str = ""):
    """
    Loguea una excepción con contexto.

    Args:
        logger: Logger a usar
        e: Excepción capturada
        context: Contexto adicional (opcional)
    """
    msg = f"{context}: {type(e).__name__}: {str(e)}" if context else f"{type(e).__name__}: {str(e)}"
    logger.error(msg, exc_info=True)


def log_api_call(logger: logging.Logger, provider: str, success: bool, tokens_in: int = 0, tokens_out: int = 0, error: str = ""):
    """
    Loguea una llamada a API de IA.

    Args:
        logger: Logger a usar
        provider: Proveedor (claude, deepseek)
        success: Si la llamada fue exitosa
        tokens_in: Tokens de entrada usados
        tokens_out: Tokens de salida generados
        error: Mensaje de error si falló
    """
    if success:
        logger.info(f"API {provider} OK | Tokens: {tokens_in} in / {tokens_out} out")
    else:
        logger.error(f"API {provider} FAILED | Error: {error}")


# Limpiar logs antiguos (más de 7 días)
def cleanup_old_logs(days: int = 7):
    """Elimina logs más antiguos que X días."""
    import time
    cutoff = time.time() - (days * 86400)

    for log_file in LOGS_DIR.glob("*.log*"):
        if log_file.stat().st_mtime < cutoff:
            try:
                log_file.unlink()
            except Exception:
                pass
