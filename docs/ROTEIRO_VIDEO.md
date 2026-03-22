# Roteiro do Vídeo — Tech Challenge Fase 2 (máx. 10 min)

---

## 1. Introdução (1 min)

- Apresentação pessoal (nome, turma)
- "O desafio é construir um pipeline batch para ingestão e análise de dados da B3 usando serviços AWS"
- Mostrar o enunciado rapidamente na tela

---

## 2. Desenho da Arquitetura (2 min)

Mostrar e explicar o fluxo:

```
yfinance (Python) → S3 (raw/) → Lambda → Glue ETL → S3 (refined/) → Athena
```

Explicar cada componente:

- **Script Python (fetch_b3_data.py)**: coleta dados de PETR4, VALE3 e IBOVESPA via yfinance
- **S3 raw/**: armazena dados brutos em Parquet, particionado por data (year/month/day)
- **Lambda (b3-trigger-glue)**: disparada automaticamente pelo evento PUT no S3
- **Glue Job (b3-etl-job)**: aplica as 3 transformações obrigatórias
- **S3 refined/**: dados transformados em Parquet, particionados por trade_date e ticker
- **Glue Catalog**: cataloga automaticamente a tabela b3_refined
- **Athena**: permite consultas SQL sobre os dados refinados

---

## 3. Demo: Ingestão — Requisitos 1 e 2 (2 min)

### O que mostrar:
1. Abrir o código `fetch_b3_data.py` e destacar:
   - Tickers coletados: PETR4, VALE3, ^BVSP
   - Uso do yfinance com período de 30 dias
   - Salvamento em Parquet e upload para S3
2. Rodar no terminal:
   ```bash
   python3 fetch_b3_data.py
   ```
3. Ir no console S3 e mostrar o arquivo em:
   ```
   raw/year=2026/month=03/day=22/b3_raw_2026-03-22.parquet
   ```

### Falar:
> "O script coleta dados diários de 3 ativos da B3, salva em formato Parquet
> e faz upload para o S3 na camada raw, particionado por ano, mês e dia."

---

## 4. Demo: Lambda — Requisitos 3 e 4 (1 min)

### O que mostrar:
1. Abrir o console Lambda → função `b3-trigger-glue`
2. Mostrar o código brevemente (recebe evento S3, chama Glue)
3. Mostrar o trigger S3 configurado (PUT, prefix `raw/`, suffix `.parquet`)
4. Ir em **Monitor → CloudWatch Logs** e mostrar que a Lambda foi acionada

### Falar:
> "Quando um arquivo Parquet é enviado para a pasta raw/ do S3, o evento
> aciona automaticamente esta Lambda, que por sua vez inicia o job de ETL no Glue."

---

## 5. Demo: Glue Job — Requisitos 5 e 6 (2 min)

### O que mostrar:
1. Abrir o Glue → job `b3-etl-job` → aba Script
2. Destacar as 3 transformações obrigatórias:

   **Transformação B — Renomear colunas:**
   > "Renomeamos Open para preco_abertura, Close para preco_fechamento,
   > High para preco_maximo, Low para preco_minimo, e assim por diante."

   **Transformação C — Cálculo com data:**
   > "Calculamos a variação diária percentual comparando o preço de
   > fechamento com o dia anterior, e a média móvel de 7 dias."

   **Transformação A — Agrupamento numérico:**
   > "Agrupamos por ticker e data, calculando a média dos preços de
   > abertura e fechamento, o preço máximo, mínimo e a soma do volume."

3. Mostrar na aba **Runs** que o job rodou com sucesso
4. Ir no S3 e mostrar a pasta `refined/` com partições:
   ```
   refined/trade_date=2026-02-05/ticker=PETR4/...
   refined/trade_date=2026-02-05/ticker=VALE3/...
   refined/trade_date=2026-02-05/ticker=BVSP/...
   ```

### Falar:
> "Os dados refinados são salvos em Parquet na pasta refined,
> particionados por data e por ticker, conforme exigido."

---

## 6. Demo: Glue Catalog — Requisito 7 (30s)

### O que mostrar:
1. Abrir **Glue → Data Catalog → Tables**
2. Mostrar a tabela `b3_refined` no database `default`
3. Mostrar o schema da tabela (colunas e tipos)

### Falar:
> "O próprio job Glue cataloga os dados automaticamente no Glue Catalog,
> criando a tabela b3_refined no database default."

---

## 7. Demo: Athena — Requisito 8 (1 min)

### O que mostrar:
1. Abrir o Athena
2. Rodar a query geral:
   ```sql
   SELECT * FROM default.b3_refined LIMIT 10;
   ```
3. Mostrar os resultados
4. Rodar uma query mais analítica:
   ```sql
   SELECT
       ticker,
       trade_date,
       preco_fechamento_medio,
       variacao_diaria_pct,
       media_movel_7d
   FROM default.b3_refined
   WHERE ticker = 'PETR4'
   ORDER BY trade_date DESC;
   ```
5. Mostrar os resultados

### Falar:
> "Os dados estão disponíveis para consulta SQL via Athena.
> Aqui podemos ver os preços, a variação diária e a média móvel
> calculados pelo nosso pipeline."

---

## 8. Encerramento (30s)

### Falar:
> "Todos os 8 requisitos foram atendidos. O pipeline funciona de ponta a ponta
> de forma automatizada: o script Python coleta e envia os dados brutos,
> o S3 aciona a Lambda, que dispara o Glue, que transforma, cataloga
> e disponibiliza os dados para consulta no Athena. Obrigado!"

---

## Checklist antes de gravar

- [ ] Console AWS logado com todas as abas abertas (S3, Lambda, Glue, Athena)
- [ ] Terminal aberto na pasta do projeto
- [ ] Rodar `python3 fetch_b3_data.py` ao vivo durante a gravação
- [ ] Queries do Athena prontas para colar
- [ ] Gravar com QuickTime ou OBS
- [ ] Conferir que o áudio está funcionando
