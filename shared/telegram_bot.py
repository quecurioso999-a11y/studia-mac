#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STUD.I.A - Bot de Telegram para Control Remoto
Permite recibir notificaciones y enviar comandos desde Telegram.

CONFIGURACION:
1. Crea un bot en @BotFather -> obtendras un TOKEN
2. Envia /start a tu bot para obtener tu CHAT_ID
3. Configura en Ajustes de STUDIA o en config.json

USO:
    from shared.telegram_bot import TelegramBot

    bot = TelegramBot.get_instance()
    bot.send("Audio generado exitosamente!")
    bot.send_file("output/audio.mp3", "Tu audio esta listo")
"""

import threading
import requests
import json
import time
import logging
from pathlib import Path
from typing import Optional, Callable, Dict, List, Any
from datetime import datetime
from queue import Queue, Empty

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACION
# ═══════════════════════════════════════════════════════════════════════════════

CONFIG_FILE = Path.home() / "studia_ultimate_config.json"

def _load_telegram_config() -> Dict[str, str]:
    """Carga configuracion de Telegram desde el archivo de config."""
    try:
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                return config.get("telegram", {})
    except Exception as e:
        logger.error(f"Error cargando config Telegram: {e}")
    return {}

def _save_telegram_config(token: str, chat_id: str):
    """Guarda configuracion de Telegram."""
    try:
        config = {}
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)

        config["telegram"] = {
            "token": token,
            "chat_id": chat_id,
            "enabled": True
        }

        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)

        logger.info("Configuracion Telegram guardada")
    except Exception as e:
        logger.error(f"Error guardando config Telegram: {e}")

# ═══════════════════════════════════════════════════════════════════════════════
# BOT DE TELEGRAM
# ═══════════════════════════════════════════════════════════════════════════════

class TelegramBot:
    """
    Bot de Telegram para STUDIA.
    Singleton thread-safe.
    """

    _instance = None
    _lock = threading.Lock()

    BASE_URL = "https://api.telegram.org/bot{token}/{method}"

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._initialized = True
        self.token: Optional[str] = None
        self.chat_id: Optional[str] = None
        self.enabled: bool = False

        # Cola de mensajes para envio asincrono
        self._queue: Queue = Queue()
        self._sender_thread: Optional[threading.Thread] = None
        self._running = False

        # Callbacks para comandos recibidos
        self._command_handlers: Dict[str, Callable] = {}
        self._listener_thread: Optional[threading.Thread] = None
        self._last_update_id = 0

        # Cargar configuracion
        self._load_config()

        # Registrar comandos por defecto
        self._register_default_commands()

    def _load_config(self):
        """Carga configuracion guardada."""
        config = _load_telegram_config()
        self.token = config.get("token", "")
        self.chat_id = config.get("chat_id", "")
        self.enabled = config.get("enabled", False) and bool(self.token) and bool(self.chat_id)

        if self.enabled:
            logger.info(f"Telegram configurado: chat_id={self.chat_id[:4]}***")

    def configure(self, token: str, chat_id: str):
        """Configura el bot con token y chat_id."""
        self.token = token
        self.chat_id = chat_id
        self.enabled = bool(token) and bool(chat_id)

        if self.enabled:
            _save_telegram_config(token, chat_id)
            logger.info("Telegram bot configurado y guardado")

            # Enviar mensaje de prueba
            self.send("STUDIA conectado! Recibiras notificaciones aqui.")

    def _api_call(self, method: str, data: dict = None, files: dict = None) -> Optional[dict]:
        """Realiza una llamada a la API de Telegram."""
        if not self.token:
            return None

        url = self.BASE_URL.format(token=self.token, method=method)

        try:
            if files:
                response = requests.post(url, data=data, files=files, timeout=30)
            else:
                response = requests.post(url, json=data, timeout=30)

            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Telegram API error: {response.status_code} - {response.text}")
        except Exception as e:
            logger.error(f"Error llamando Telegram API: {e}")

        return None

    # ═══════════════════════════════════════════════════════════════════════════
    # ENVIO DE MENSAJES
    # ═══════════════════════════════════════════════════════════════════════════

    def send(self, text: str, parse_mode: str = "HTML") -> bool:
        """
        Envia un mensaje de texto.

        Args:
            text: Mensaje a enviar (soporta HTML basico)
            parse_mode: "HTML" o "Markdown"
        """
        if not self.enabled:
            logger.debug(f"Telegram no habilitado, mensaje ignorado: {text[:50]}...")
            return False

        data = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": parse_mode
        }

        result = self._api_call("sendMessage", data)
        return result is not None and result.get("ok", False)

    def send_async(self, text: str):
        """Envia mensaje de forma asincrona (no bloquea)."""
        if not self.enabled:
            return

        self._queue.put(("text", text))
        self._ensure_sender_running()

    def send_file(self, file_path: str, caption: str = "") -> bool:
        """
        Envia un archivo (audio, imagen, documento).

        Args:
            file_path: Ruta al archivo
            caption: Texto opcional
        """
        if not self.enabled:
            return False

        path = Path(file_path)
        if not path.exists():
            logger.error(f"Archivo no existe: {file_path}")
            return False

        # Determinar tipo de archivo
        ext = path.suffix.lower()
        if ext in ['.mp3', '.wav', '.ogg', '.m4a']:
            method = "sendAudio"
            file_key = "audio"
        elif ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
            method = "sendPhoto"
            file_key = "photo"
        elif ext in ['.mp4', '.avi', '.mov', '.webm']:
            method = "sendVideo"
            file_key = "video"
        else:
            method = "sendDocument"
            file_key = "document"

        data = {"chat_id": self.chat_id}
        if caption:
            data["caption"] = caption

        with open(path, 'rb') as f:
            files = {file_key: f}
            result = self._api_call(method, data, files)

        return result is not None and result.get("ok", False)

    def notify_complete(self, task_type: str, details: str = "", file_path: str = None):
        """
        Notifica que una tarea ha terminado.

        Args:
            task_type: Tipo de tarea (audio, video, guion, etc.)
            details: Detalles adicionales
            file_path: Archivo generado (opcional)
        """
        emoji_map = {
            "audio": "🎙️",
            "video": "🎬",
            "guion": "📝",
            "imagen": "🖼️",
            "prompts": "✨",
            "thumbnail": "🎨"
        }
        emoji = emoji_map.get(task_type.lower(), "✅")

        message = f"{emoji} <b>STUDIA - {task_type.upper()} COMPLETADO</b>\n\n"
        if details:
            message += f"{details}\n\n"
        message += f"<i>{datetime.now().strftime('%H:%M:%S')}</i>"

        self.send(message)

        if file_path and Path(file_path).exists():
            self.send_file(file_path, f"Archivo: {Path(file_path).name}")

    def notify_error(self, task_type: str, error: str):
        """Notifica un error."""
        message = f"❌ <b>ERROR en {task_type.upper()}</b>\n\n{error}\n\n<i>{datetime.now().strftime('%H:%M:%S')}</i>"
        self.send(message)

    # ═══════════════════════════════════════════════════════════════════════════
    # ENVIO ASINCRONO
    # ═══════════════════════════════════════════════════════════════════════════

    def _ensure_sender_running(self):
        """Asegura que el thread de envio esta corriendo."""
        if self._sender_thread is None or not self._sender_thread.is_alive():
            self._running = True
            self._sender_thread = threading.Thread(target=self._sender_loop, daemon=True)
            self._sender_thread.start()

    def _sender_loop(self):
        """Loop de envio de mensajes en background."""
        while self._running:
            try:
                msg_type, content = self._queue.get(timeout=1)
                if msg_type == "text":
                    self.send(content)
                elif msg_type == "file":
                    path, caption = content
                    self.send_file(path, caption)
            except Empty:
                continue
            except Exception as e:
                logger.error(f"Error en sender loop: {e}")

    # ═══════════════════════════════════════════════════════════════════════════
    # RECEPCION DE COMANDOS
    # ═══════════════════════════════════════════════════════════════════════════

    def register_command(self, command: str, handler: Callable[[str], str]):
        """
        Registra un handler para un comando.

        Args:
            command: Comando sin / (ej: "status")
            handler: Funcion que recibe argumentos y devuelve respuesta
        """
        self._command_handlers[command.lower()] = handler
        logger.info(f"Comando /{command} registrado")

    def _register_default_commands(self):
        """Registra comandos por defecto."""

        def cmd_help(args):
            commands = list(self._command_handlers.keys())
            return "📋 <b>Comandos disponibles:</b>\n\n" + "\n".join(f"/{c}" for c in commands)

        def cmd_status(args):
            return "✅ STUDIA esta funcionando\n\nUsa /help para ver comandos"

        def cmd_ping(args):
            return "🏓 Pong!"

        self.register_command("help", cmd_help)
        self.register_command("start", cmd_help)
        self.register_command("status", cmd_status)
        self.register_command("ping", cmd_ping)

    def start_listening(self):
        """Inicia el listener de comandos entrantes."""
        if not self.enabled:
            logger.warning("No se puede iniciar listener: Telegram no configurado")
            return

        if self._listener_thread and self._listener_thread.is_alive():
            return

        self._running = True
        self._listener_thread = threading.Thread(target=self._listener_loop, daemon=True)
        self._listener_thread.start()
        logger.info("Telegram listener iniciado")

    def stop_listening(self):
        """Detiene el listener."""
        self._running = False

    def _listener_loop(self):
        """Loop que escucha nuevos mensajes."""
        while self._running:
            try:
                updates = self._get_updates()
                for update in updates:
                    self._process_update(update)
                time.sleep(1)
            except Exception as e:
                logger.error(f"Error en listener: {e}")
                time.sleep(5)

    def _get_updates(self) -> List[dict]:
        """Obtiene nuevos mensajes."""
        data = {
            "offset": self._last_update_id + 1,
            "timeout": 30
        }
        result = self._api_call("getUpdates", data)

        if result and result.get("ok"):
            return result.get("result", [])
        return []

    def _process_update(self, update: dict):
        """Procesa un update (mensaje recibido)."""
        self._last_update_id = update.get("update_id", self._last_update_id)

        message = update.get("message", {})
        text = message.get("text", "")
        chat_id = str(message.get("chat", {}).get("id", ""))

        # Solo procesar mensajes de nuestro chat
        if chat_id != self.chat_id:
            return

        if not text.startswith("/"):
            return

        # Parsear comando
        parts = text[1:].split(maxsplit=1)
        command = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""

        logger.info(f"Comando recibido: /{command} {args}")

        # Ejecutar handler
        if command in self._command_handlers:
            try:
                response = self._command_handlers[command](args)
                if response:
                    self.send(response)
            except Exception as e:
                logger.error(f"Error ejecutando /{command}: {e}")
                self.send(f"❌ Error ejecutando comando: {e}")
        else:
            self.send(f"❓ Comando desconocido: /{command}\n\nUsa /help")

    # ═══════════════════════════════════════════════════════════════════════════
    # UTILIDADES
    # ═══════════════════════════════════════════════════════════════════════════

    @classmethod
    def get_instance(cls) -> 'TelegramBot':
        """Obtiene la instancia singleton."""
        return cls()

    def is_configured(self) -> bool:
        """Verifica si el bot esta configurado."""
        return self.enabled

    def get_chat_id_from_update(self) -> Optional[str]:
        """
        Obtiene el chat_id del primer mensaje recibido.
        Util para configuracion inicial.
        """
        if not self.token:
            return None

        result = self._api_call("getUpdates", {"limit": 1})
        if result and result.get("ok"):
            updates = result.get("result", [])
            if updates:
                return str(updates[0].get("message", {}).get("chat", {}).get("id"))
        return None


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCIONES DE CONVENIENCIA
# ═══════════════════════════════════════════════════════════════════════════════

def telegram_send(text: str):
    """Enviar mensaje rapido."""
    TelegramBot.get_instance().send_async(text)

def telegram_notify(task_type: str, details: str = "", file_path: str = None):
    """Notificar tarea completada."""
    TelegramBot.get_instance().notify_complete(task_type, details, file_path)

def telegram_error(task_type: str, error: str):
    """Notificar error."""
    TelegramBot.get_instance().notify_error(task_type, error)


# ═══════════════════════════════════════════════════════════════════════════════
# CLI PARA CONFIGURACION
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys

    print("=" * 50)
    print("STUDIA - Configuracion de Telegram Bot")
    print("=" * 50)
    print()
    print("PASOS:")
    print("1. Abre Telegram y busca @BotFather")
    print("2. Envia /newbot y sigue las instrucciones")
    print("3. Copia el TOKEN que te da BotFather")
    print("4. Envia cualquier mensaje a tu nuevo bot")
    print("5. Ejecuta este script con el token")
    print()

    if len(sys.argv) < 2:
        print("Uso: python telegram_bot.py <TOKEN>")
        print()
        print("Ejemplo:")
        print("  python telegram_bot.py 123456789:ABCdefGHI...")
        sys.exit(1)

    token = sys.argv[1]

    print(f"Token recibido: {token[:10]}...")
    print("Buscando tu chat_id...")

    bot = TelegramBot()
    bot.token = token

    # Esperar a que el usuario envie un mensaje
    print("\n>>> Envia un mensaje a tu bot en Telegram <<<\n")

    for i in range(30):
        chat_id = bot.get_chat_id_from_update()
        if chat_id:
            print(f"Chat ID encontrado: {chat_id}")
            bot.configure(token, chat_id)
            print()
            print("=" * 50)
            print("CONFIGURACION COMPLETADA!")
            print("=" * 50)
            print()
            print("Ahora recibiras notificaciones de STUDIA en Telegram.")
            break
        print(f"Esperando mensaje... ({30-i}s)")
        time.sleep(1)
    else:
        print("Timeout - no se recibio ningun mensaje")
        print("Intenta de nuevo despues de enviar un mensaje al bot")
