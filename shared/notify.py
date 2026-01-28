#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Helper para enviar notificaciones Telegram.
Usa la configuración del usuario desde telegram_bot.py
"""

def send(msg):
    """Envia mensaje a Telegram si está configurado."""
    try:
        from shared.telegram_bot import telegram_notify
        telegram_notify("STUDIA", msg)
    except:
        pass

def progress(task, status="completado"):
    """Notifica progreso."""
    send(f"✅ {task} {status}")

def error(task, err):
    """Notifica error."""
    send(f"❌ {task}\n{err}")

def info(msg):
    """Info general."""
    send(f"ℹ️ {msg}")
