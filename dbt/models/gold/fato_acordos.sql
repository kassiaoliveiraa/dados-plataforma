-- Fato de acordos para os painéis de Recuperação de Crédito.
select
    id_acordo,
    id_devedor_hash,
    data_acordo,
    valor_acordo,
    qtd_parcelas,
    safe_divide(valor_acordo, qtd_parcelas) as valor_parcela_medio
from {{ ref('silver_acordos') }}
