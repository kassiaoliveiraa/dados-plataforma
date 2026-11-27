# dados-plataforma

Código da plataforma de dados (**conteúdo fictício, para teste**): ingestão em Python, transformações em dbt e infraestrutura no Google Cloud (região São Paulo).

📚 **Documentação para usuários:** veja o portal no repositório `dados-docs`.

## Estrutura

```
ingestion/           Extração das fontes (Python)
  common/            Funções compartilhadas: bronze, alertas por e-mail, log de cargas
  sistema_juridico/  Extração do sistema jurídico
  sistema_cobranca/  Extração do sistema de cobrança
  documentos/        Extração de texto de PDF e DOCX (com OCR)
dbt/                 Transformações: silver, gold, snapshots e testes
infra/               Scripts de criação e configuração da infraestrutura
tests/               Testes automatizados do código Python
run_pipeline.py      Orquestra a rotina: ordem, retentativas, log de cargas e alerta
```

## Como rodar localmente

```bash
pip install -r requirements.txt
cp .env.example .env    # preencha as variáveis (nunca suba o .env para o Git)
python -m ingestion.sistema_cobranca.extract --data 2026-12-07   # uma fonte
python run_pipeline.py --data hoje                               # rotina completa
```

## Rotina e monitoramento

O cron da VM chama o `run_pipeline.py`, que roda cada etapa na ordem, tenta de novo em caso de falha, grava uma linha por etapa em `gold_gestao.log_cargas` e, se algo falhar, envia **um** alerta por e-mail. Para adicionar uma fonte nova, crie o módulo em `ingestion/` e inclua uma `Etapa` em `etapas_padrao()`.

Sem as variáveis de SMTP preenchidas (ambiente local), o alerta só aparece no log.

## Regras

- **Nunca** subir dados, senhas ou o arquivo `.env` para o repositório.
- Toda mudança entra por Pull Request e passa pelo CI antes do merge.
- Dados ficam somente na região São Paulo (`southamerica-east1`).
