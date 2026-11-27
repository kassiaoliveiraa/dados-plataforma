"""Orquestra a rotina diária: roda as etapas na ordem, com retentativas,
registra cada execução no log de cargas e envia alerta por e-mail se algo falhar.

Disparado pelo cron da VM, por exemplo:
    0 4 * * *  cd /opt/dados-plataforma && python run_pipeline.py --data hoje
"""

from __future__ import annotations

import argparse
import logging
import subprocess
import sys
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime

from ingestion.common.alertas import enviar_alerta
from ingestion.common.log_cargas import RegistroCarga, gravar_registro

logger = logging.getLogger("run_pipeline")


@dataclass
class Etapa:
    """Uma tarefa independente da rotina."""

    nome: str
    fonte: str
    comando: list[str]
    tentativas: int = 3
    espera_segundos: float = 60.0
    obrigatoria: bool = True  # se falhar, as próximas etapas não rodam


def etapas_padrao(data_ref: str) -> list[Etapa]:
    """Ordem da rotina. Cada fonte nova entra aqui como uma etapa."""
    python = sys.executable
    return [
        Etapa(
            "extrair_cobranca",
            "sistema_cobranca",
            [python, "-m", "ingestion.sistema_cobranca.extract", "--data", data_ref],
        ),
        Etapa("dbt_build", "dbt", ["dbt", "build", "--project-dir", "dbt"], tentativas=1),
    ]


def executar_comando(comando: list[str]) -> None:
    """Roda o comando e levanta erro se ele falhar."""
    subprocess.run(comando, check=True, capture_output=True, text=True)


def rodar_etapa(
    etapa: Etapa,
    id_execucao: str,
    executar: Callable[[list[str]], None] = executar_comando,
    dormir: Callable[[float], None] = time.sleep,
) -> RegistroCarga:
    """Roda uma etapa com retentativas e devolve o registro da execução."""
    registro = RegistroCarga(id_execucao, etapa.nome, etapa.fonte, datetime.now(UTC))
    for tentativa in range(1, etapa.tentativas + 1):
        registro.tentativas = tentativa
        try:
            executar(etapa.comando)
            registro.finalizar("sucesso")
            return registro
        except (subprocess.CalledProcessError, OSError) as erro:
            logger.warning(
                "%s falhou (tentativa %d/%d): %s",
                etapa.nome,
                tentativa,
                etapa.tentativas,
                type(erro).__name__,
            )
            if tentativa < etapa.tentativas:
                dormir(etapa.espera_segundos * tentativa)
            else:
                registro.finalizar("falha", erro=type(erro).__name__)
    return registro


def rodar_pipeline(
    etapas: list[Etapa],
    executar: Callable[[list[str]], None] = executar_comando,
    dormir: Callable[[float], None] = time.sleep,
    cliente_bq=None,
    alertar: Callable[[str], bool] = enviar_alerta,
) -> list[RegistroCarga]:
    """Roda todas as etapas e devolve os registros. Alerta uma vez no fim se houver falha."""
    id_execucao = uuid.uuid4().hex[:12]
    registros: list[RegistroCarga] = []
    for etapa in etapas:
        registro = rodar_etapa(etapa, id_execucao, executar, dormir)
        gravar_registro(registro, cliente_bq)
        registros.append(registro)
        if registro.status == "falha" and etapa.obrigatoria:
            logger.error("etapa obrigatória %s falhou; interrompendo a rotina", etapa.nome)
            break

    falhas = [r for r in registros if r.status == "falha"]
    if falhas:
        detalhes = "; ".join(f"{r.etapa} ({r.erro}, {r.tentativas} tentativa(s))" for r in falhas)
        alertar(f"Execução {id_execucao}: {len(falhas)} etapa(s) falharam: {detalhes}")
    return registros


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="hoje", help="Data de referência AAAA-MM-DD ou 'hoje'")
    args = parser.parse_args()
    data_ref = date.today().isoformat() if args.data == "hoje" else args.data
    registros = rodar_pipeline(etapas_padrao(data_ref))
    return 0 if all(r.status == "sucesso" for r in registros) else 1


if __name__ == "__main__":
    sys.exit(main())
