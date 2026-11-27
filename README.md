# dados-plataforma

Código da plataforma de dados (**conteúdo fictício, para teste**): ingestão em Python, transformações em dbt e infraestrutura no Google Cloud (região São Paulo).

📚 **Documentação para usuários:** veja o portal no repositório `dados-docs`.

## Estrutura

```
ingestion/           Extração das fontes (Python)
  common/            Funções compartilhadas: gravação no bronze, alertas
  sistema_juridico/  Extração do sistema jurídico
  sistema_cobranca/  Extração do sistema de cobrança
  documentos/        Extração de texto de PDF e DOCX (com OCR)
dbt/                 Transformações: silver, gold, snapshots e testes
infra/               Scripts de criação e configuração da infraestrutura
tests/               Testes automatizados do código Python
```

## Como rodar localmente

```bash
pip install -r requirements.txt
cp .env.example .env    # preencha as variáveis (nunca suba o .env para o Git)
python -m ingestion.sistema_cobranca.extract --data 2026-12-07
```

## Regras

- **Nunca** subir dados, senhas ou o arquivo `.env` para o repositório.
- Toda mudança entra por Pull Request e passa pelo CI antes do merge.
- Dados ficam somente na região São Paulo (`southamerica-east1`).
