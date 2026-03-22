# Roteiro do Vídeo — Tech Challenge Fase 2 (máx. 10 min)

---

## Mariana (~2min30s) — Introdução e Arquitetura

- Apresentar o grupo
- Contextualizar o desafio: pipeline batch para dados da B3
- Mostrar o diagrama da arquitetura (`docs/arquitetura_pipeline_b3.png`)
- Explicar o fluxo: yfinance → S3 raw → Lambda → Glue → S3 refined → Athena
- Passar para o Doglas

---

## Doglas (~2min30s) — Ingestão e Lambda (Requisitos 1, 2, 3, 4)

- Mostrar o código `fetch_b3_data.py` (tickers, yfinance, parquet, upload S3)
- Rodar o script ao vivo no terminal
- Mostrar o arquivo no console S3 em `raw/year=.../month=.../day=.../`
- Abrir a Lambda `b3-trigger-glue` no console
- Mostrar o trigger S3 configurado (PUT, prefix `raw/`, suffix `.parquet`)
- Passar para o Ricardo

---

## Ricardo (~2min30s) — Glue Job e Refined (Requisitos 5, 6)

- Abrir o Glue Job `b3-etl-job` e mostrar o script
- Destacar as 3 transformações:
  - **B**: Renomear colunas (Open → preco_abertura, Close → preco_fechamento, etc.)
  - **C**: Variação diária (%) e média móvel 7 dias
  - **A**: Agrupamento por ticker/data com média, max, min, soma
- Mostrar na aba Runs que o job rodou com sucesso
- Mostrar no S3 a pasta `refined/` com partições por data e ticker
- Passar para o Silvio

---

## Silvio (~2min) — Catalog, Athena e Encerramento (Requisitos 7, 8)

- Abrir Glue Data Catalog e mostrar a tabela `b3_refined` no database `default`
- Abrir o Athena e rodar queries:
  - `SELECT * FROM default.b3_refined LIMIT 10;`
  - Query filtrando por ticker com variação diária e média móvel
- Mostrar os resultados
- Encerrar: todos os 8 requisitos atendidos, pipeline funciona de ponta a ponta

---

## Resumo

| Apresentador | Seções | Requisitos | Tempo |
| :--- | :--- | :---: | :---: |
| **Mariana** | Introdução + Arquitetura | — | ~2min30s |
| **Doglas** | Ingestão + Lambda | 1, 2, 3, 4 | ~2min30s |
| **Ricardo** | Glue Job + Refined | 5, 6 | ~2min30s |
| **Silvio** | Catalog + Athena + Encerramento | 7, 8 | ~2min |
| | | **Total** | **~9min30s** |

---

## Checklist antes de gravar

- [ ] Console AWS logado com abas abertas (S3, Lambda, Glue, Athena)
- [ ] Terminal aberto na pasta do projeto
- [ ] Imagem da arquitetura pronta
- [ ] Queries do Athena prontas para colar
- [ ] Áudio de todos funcionando
