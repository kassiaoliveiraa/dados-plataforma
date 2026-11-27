# Infraestrutura

Recursos no Google Cloud, todos na região **São Paulo (`southamerica-east1`)**.

| Recurso | Nome (exemplo) | Observação |
|---|---|---|
| Projeto | `dados-escritorio` | Exclusivo do escritório |
| Bucket bronze | `dados-escritorio-bronze` | Versionamento ligado, sem acesso público |
| Datasets BigQuery | `bronze`, `silver`, `gold_<area>`, `snapshots` | Um dataset gold por área |
| VM | `vm-ingestao` (e2-medium) | Snapshot diário do disco |
| Conta de serviço | `sa-ingestao` | Só escreve no bronze |
| Conta de serviço | `sa-dbt` | Lê bronze, escreve silver/gold |

## Comandos de criação (exemplo)

```bash
gcloud storage buckets create gs://dados-escritorio-bronze \
  --location=southamerica-east1 --uniform-bucket-level-access --public-access-prevention

bq --location=southamerica-east1 mk --dataset dados-escritorio:silver
```
