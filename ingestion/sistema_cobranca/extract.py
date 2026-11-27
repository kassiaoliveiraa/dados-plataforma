"""Extração do sistema de cobrança (exemplo com dados fictícios)."""

from __future__ import annotations

import argparse
import logging
import sys

from ingestion.common.alertas import enviar_alerta
from ingestion.common.bronze import gravar_bronze

FONTE = "sistema_cobranca"

logger = logging.getLogger(__name__)


def buscar_acordos(data: str) -> list[dict]:
    """Busca os acordos de uma data. Aqui, retorna dados fictícios."""
    return [
        {"id_acordo": 1, "id_devedor": "D001", "valor": 1500.00, "parcelas": 3, "data": data},
        {"id_acordo": 2, "id_devedor": "D002", "valor": 800.00, "parcelas": 2, "data": data},
    ]


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, help="Data no formato AAAA-MM-DD")
    parser.add_argument("--alertar", action="store_true", help="Envia alerta em caso de falha")
    args = parser.parse_args()
    try:
        acordos = buscar_acordos(args.data)
        caminho = gravar_bronze(acordos, FONTE, "acordos")
        logger.info("%d acordos gravados em %s", len(acordos), caminho)
        return 0
    except Exception as erro:  # noqa: BLE001
        # Quando roda pelo run_pipeline, o alerta é enviado por ele, uma vez só.
        logger.exception("falha na extração de %s", FONTE)
        if args.alertar:
            enviar_alerta(f"falha na extração de {FONTE}: {type(erro).__name__}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
