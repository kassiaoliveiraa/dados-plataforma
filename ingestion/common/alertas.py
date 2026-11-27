"""Envio de alertas de falha da rotina (Telegram)."""

from __future__ import annotations

import os

import requests


def enviar_alerta(mensagem: str) -> None:
    """Envia uma mensagem curta, sem dados sensíveis, para o canal de alertas."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print(f"[ALERTA] {mensagem}")
        return
    requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": f"⚠️ Plataforma de dados: {mensagem}"},
        timeout=10,
    )
