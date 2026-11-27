"""Gravação de arquivos crus na camada bronze.

Cada extração é salva com a data e hora da carga no caminho, para que nada
seja sobrescrito e qualquer dia possa ser reprocessado.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime


def caminho_bronze(fonte: str, entidade: str, momento: datetime | None = None) -> str:
    """Monta o caminho do arquivo no bronze.

    Exemplo: ``sistema_cobranca/acordos/data=2026-12-07/carga=20261207T050000Z.json``
    """
    momento = momento or datetime.now(UTC)
    return (
        f"{fonte}/{entidade}/data={momento:%Y-%m-%d}/"
        f"carga={momento:%Y%m%dT%H%M%SZ}.json"
    )


def gravar_bronze(registros: list[dict], fonte: str, entidade: str, bucket=None) -> str:
    """Grava os registros como JSON no bucket do bronze e devolve o caminho.

    ``bucket`` é um objeto ``google.cloud.storage.Bucket``. Sem bucket (testes),
    apenas devolve o caminho e o conteúdo serializado é descartado.
    """
    caminho = caminho_bronze(fonte, entidade)
    conteudo = json.dumps(registros, ensure_ascii=False, default=str)
    if bucket is not None:
        bucket.blob(caminho).upload_from_string(conteudo, content_type="application/json")
    return caminho
