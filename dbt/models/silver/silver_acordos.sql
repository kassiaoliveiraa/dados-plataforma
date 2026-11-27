-- Acordos limpos: tipos corretos, uma linha por acordo (última versão), devedor pseudonimizado.
with origem as (
    select
        cast(id_acordo as int64)                     as id_acordo,
        to_hex(sha256(cast(id_devedor as string)))   as id_devedor_hash,
        cast(valor as numeric)                       as valor_acordo,
        cast(parcelas as int64)                      as qtd_parcelas,
        cast(data as date)                           as data_acordo,
        carregado_em,
        row_number() over (partition by id_acordo order by carregado_em desc) as versao
    from {{ source('bronze', 'cobranca_acordos') }}
)

select * except (versao)
from origem
where versao = 1
