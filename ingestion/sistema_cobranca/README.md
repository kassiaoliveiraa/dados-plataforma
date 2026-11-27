# Ingestão: sistema de cobrança

Extrai acordos e parcelas do sistema de cobrança e grava no bronze.

| Item | Valor |
|---|---|
| Frequência | Diária, 5h |
| Entidades | `acordos`, `parcelas` |
| Destino | `gs://<bucket-bronze>/sistema_cobranca/<entidade>/data=AAAA-MM-DD/` |
| Em caso de falha | Envia alerta e encerra com código de erro |

## Execução

```bash
python -m ingestion.sistema_cobranca.extract --data 2026-12-07
```
