"""Envio de alertas de falha da rotina por e-mail (SMTP).

Os alertas dizem apenas a etapa e o tipo de erro. Nunca incluir dados
pessoais, valores ou trechos de documentos na mensagem.
"""

from __future__ import annotations

import logging
import os
import smtplib
from email.message import EmailMessage

logger = logging.getLogger(__name__)

ASSUNTO_PADRAO = "[Plataforma de dados] Falha na rotina"


def montar_email(mensagem: str, remetente: str, destinatarios: list[str]) -> EmailMessage:
    """Monta o e-mail de alerta."""
    email = EmailMessage()
    email["Subject"] = ASSUNTO_PADRAO
    email["From"] = remetente
    email["To"] = ", ".join(destinatarios)
    email.set_content(
        f"{mensagem}\n\n"
        "Veja o painel Saúde dos dados e o runbook no portal para os próximos passos."
    )
    return email


def enviar_alerta(mensagem: str) -> bool:
    """Envia o alerta por e-mail. Devolve True se enviou.

    Sem configuração de SMTP (ex.: ambiente local ou testes), apenas registra
    no log. A senha vem do Secret Manager em produção, nunca do código.
    """
    host = os.getenv("SMTP_HOST")
    destinatarios = [
        d.strip() for d in os.getenv("ALERTA_DESTINATARIOS", "").split(",") if d.strip()
    ]
    if not host or not destinatarios:
        logger.warning("alerta (sem SMTP configurado): %s", mensagem)
        return False

    remetente = os.getenv("ALERTA_REMETENTE", os.getenv("SMTP_USUARIO", ""))
    email = montar_email(mensagem, remetente, destinatarios)
    try:
        with smtplib.SMTP(host, int(os.getenv("SMTP_PORTA", "587")), timeout=20) as smtp:
            smtp.starttls()
            usuario, senha = os.getenv("SMTP_USUARIO"), os.getenv("SMTP_SENHA")
            if usuario and senha:
                smtp.login(usuario, senha)
            smtp.send_message(email)
    except (OSError, smtplib.SMTPException):
        logger.exception("falha ao enviar o alerta por e-mail")
        return False
    logger.info("alerta enviado para %d destinatário(s)", len(destinatarios))
    return True
