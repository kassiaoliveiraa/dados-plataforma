"""Registro de cada execução da rotina (tabela gold_gestao.log_cargas).

Cada etapa gera uma linha: fonte, etapa, início, fim, status, linhas e erro.
Esse log alimenta o painel "Saúde dos dados".
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime

logger = logging.getLogger(__name__)

TABELA_LOG = "gold_gestao.log_cargas"


@dataclass
class RegistroCarga:
    """Uma execução de uma etapa da rotina."""

    id_execucao: str
    etapa: str
    fonte: str
    inicio: datetime
    fim: datetime | None = None
    status: str = "em_andamento"  # em_andamento | sucesso | falha
    linhas: int | None = None
    tentativas: int = 1
    erro: str | None = None
    extras: dict = field(default_factory=dict)

    def finalizar(self, status: str, linhas: int | None = None, erro: str | None = None) -> None:
        self.fim = datetime.now(UTC)
        self.status = status
        self.linhas = linhas
        self.erro = erro

    @property
    def duracao_segundos(self) -> float | None:
        return (self.fim - self.inicio).total_seconds() if self.fim else None

    def como_linha(self) -> dict:
        """Linha pronta para gravar no BigQuery (datas em ISO, UTC)."""
        linha = asdict(self)
        linha["inicio"] = self.inicio.isoformat()
        linha["fim"] = self.fim.isoformat() if self.fim else None
        linha["duracao_segundos"] = self.duracao_segundos
        linha["extras"] = json.dumps(self.extras, ensure_ascii=False)
        return linha


def gravar_registro(registro: RegistroCarga, cliente_bq=None, tabela: str = TABELA_LOG) -> dict:
    """Grava o registro no BigQuery. Sem cliente (local/testes), só registra no log."""
    linha = registro.como_linha()
    if cliente_bq is None:
        logger.info("log_cargas: %s", json.dumps(linha, ensure_ascii=False))
        return linha
    erros = cliente_bq.insert_rows_json(tabela, [linha])
    if erros:
        logger.error("falha ao gravar log_cargas: %s", erros)
    return linha
