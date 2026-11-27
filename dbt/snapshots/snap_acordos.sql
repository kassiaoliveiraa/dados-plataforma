{% snapshot snap_acordos %}
{{ config(target_schema='snapshots', unique_key='id_acordo', strategy='timestamp', updated_at='carregado_em') }}
-- Guarda o histórico de cada acordo (SCD tipo 2): o que mudou e quando.
select * from {{ ref('silver_acordos') }}
{% endsnapshot %}
