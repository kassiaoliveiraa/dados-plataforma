from unittest.mock import MagicMock, patch

from ingestion.common.alertas import enviar_alerta, montar_email


def test_sem_smtp_configurado_nao_envia(monkeypatch):
    monkeypatch.delenv("SMTP_HOST", raising=False)
    monkeypatch.delenv("ALERTA_DESTINATARIOS", raising=False)
    assert enviar_alerta("teste") is False


def test_montar_email_tem_assunto_e_destinatarios():
    email = montar_email(
        "falhou", "rotina@exemplo.com.br", ["a@exemplo.com.br", "b@exemplo.com.br"]
    )
    assert email["Subject"].startswith("[Plataforma de dados]")
    assert email["To"] == "a@exemplo.com.br, b@exemplo.com.br"
    assert "falhou" in email.get_content()


def test_envia_pelo_smtp(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", "smtp.exemplo.invalido")
    monkeypatch.setenv("ALERTA_DESTINATARIOS", "dados@exemplo.com.br")
    monkeypatch.setenv("SMTP_USUARIO", "rotina@exemplo.com.br")
    monkeypatch.setenv("SMTP_SENHA", "nao-e-real")
    smtp = MagicMock()
    with patch("ingestion.common.alertas.smtplib.SMTP") as classe:
        classe.return_value.__enter__.return_value = smtp
        assert enviar_alerta("falha no dbt") is True
    smtp.starttls.assert_called_once()
    smtp.login.assert_called_once_with("rotina@exemplo.com.br", "nao-e-real")
    smtp.send_message.assert_called_once()
