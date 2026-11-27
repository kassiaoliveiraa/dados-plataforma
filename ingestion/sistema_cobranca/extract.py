"""Extração do sistema de cobrança (exemplo com dados fictícios)."""

from __future__ import annotations

import argparse
import sys

from ingestion.common.alertas import enviar_alerta
from ingestion.common.bronze import gravar_bronze

FONTE = "sistema_cobranca"


def buscar_acordos(data: str) -> list[dict]:
    """Busca os acordos de uma data. Aqui, retorna dados fictícios."""
    return [
        {"id_acordo": 1, "id_devedor": "D001", "valor": 1500.00, "parcelas": 3, "data": data},
        {"id_acordo": 2, "id_devedor": "D002", "valor": 800.00, "parcelas": 2, "data": data},
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, help="Data no formato AAAA-MM-DD")
    args = parser.parse_args()
    try:
        acordos = buscar_acordos(args.data)
        caminho = gravar_bronze(acordos, FONTE, "acordos")
        print(f"{len(acordos)} acordos gravados em {caminho}")
        return 0
    except Exception as erro:  # noqa: BLE001
        enviar_alerta(f"falha na extração de {FONTE}: {type(erro).__name__}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
