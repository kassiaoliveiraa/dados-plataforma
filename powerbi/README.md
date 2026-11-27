# Power BI

Painéis versionados no formato **PBIP** com modelo semântico em **TMDL**. Uma pasta por área e uma subpasta por painel:

```
powerbi/
├── recuperacao/carteira-recuperacao/
└── gestao/custos-plataforma/ · acessos/ · saude-dos-dados/
```

## Regras

- Salve sempre como projeto (`.pbip`), nunca `.pbix`.
- O `cache.abf` **contém dados** e está no `.gitignore`. Confira antes de cada commit.
- Mudança em tabela gold e no painel que a usa vão no **mesmo Pull Request**.
- Publicação manual no workspace da área, depois do merge (licença Pro).
- Atualize a página do painel no portal (`dados-docs/docs/paineis/`).
