from datetime import UTC, datetime

from ingestion.common.bronze import caminho_bronze
from ingestion.documentos.extract_docs import extrair_campos


def test_caminho_bronze_tem_data_e_carga():
    momento = datetime(2026, 12, 7, 5, 0, 0, tzinfo=UTC)
    assert (
        caminho_bronze("sistema_cobranca", "acordos", momento)
        == "sistema_cobranca/acordos/data=2026-12-07/carga=20261207T050000Z.json"
    )


def test_extrair_campos_de_texto():
    texto = "Processo 0001234-56.2026.8.17.0001, acordo de R$ 1.500,00."
    campos = extrair_campos(texto)
    assert campos["numeros_processo"] == ["0001234-56.2026.8.17.0001"]
    assert campos["valores"] == ["R$ 1.500,00"]
