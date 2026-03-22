# Setup AWS — Tech Challenge Fase 2

## Arquitetura

```
yfinance → fetch_b3_data.py → S3 (raw/)
                                  ↓ (evento S3)
                              Lambda
                                  ↓
                              Glue Job (ETL)
                                  ↓
                              S3 (refined/) + Glue Catalog
                                  ↓
                              Athena (SQL)
```

---

## Pré-requisitos já feitos

- [x] Bucket S3: `8mlet-tech-challenge-2` (sa-east-1)
- [x] Pastas: `raw/` e `refined/`
- [x] IAM user com `AmazonS3FullAccess`
- [x] `aws configure` feito localmente
- [x] Script `fetch_b3_data.py` funcionando

---

## Etapa 2: Criar o Glue Job

### 2.1 Criar IAM Role para o Glue

1. Abrir **IAM → Roles → Create Role**
2. Trusted entity: **AWS service → Glue**
3. Anexar policies:
   - `AmazonS3FullAccess`
   - `AWSGlueServiceRole`
4. Nome sugerido: `AWSGlueServiceRole-b3-etl`

### 2.2 Upload do script para o S3

```bash
aws s3 cp glue_etl_job.py s3://8mlet-tech-challenge-2/scripts/glue_etl_job.py
```

### 2.3 Criar o Job no Glue

1. Abrir **AWS Glue → ETL Jobs → Script editor**
2. Escolher **Spark** como engine
3. Em **Job details**:
   - Job name: `b3-etl-job`
   - IAM Role: `AWSGlueServiceRole-b3-etl`
   - Script location: `s3://8mlet-tech-challenge-2/scripts/glue_etl_job.py`
   - Worker type: `G.1X` (menor custo)
   - Number of workers: `2`
   - Glue version: `Glue 4.0`
4. Salvar e executar manualmente para testar

### 2.4 Verificar o resultado

```bash
aws s3 ls s3://8mlet-tech-challenge-2/refined/ --recursive
```

---

## Etapa 3: Criar a Lambda

### 3.1 Criar IAM Role para a Lambda

1. Abrir **IAM → Roles → Create Role**
2. Trusted entity: **AWS service → Lambda**
3. Anexar policies:
   - `AWSLambdaBasicExecutionRole`
   - `AWSGlueServiceRole` (para chamar o Glue)
4. Nome sugerido: `LambdaGlueTriggerRole`

### 3.2 Criar a função Lambda

1. Abrir **Lambda → Create function**
2. Nome: `b3-trigger-glue`
3. Runtime: **Python 3.12**
4. Role: `LambdaGlueTriggerRole`
5. Colar o conteúdo de `lambda_trigger_glue.py`
6. Em **Configuration → General → Timeout**: colocar **30 segundos**

### 3.3 Adicionar trigger S3

1. Na página da Lambda, clicar **Add trigger**
2. Source: **S3**
3. Bucket: `8mlet-tech-challenge-2`
4. Event type: `PUT`
5. Prefix: `raw/`
6. Suffix: `.parquet`
7. Salvar

---

## Etapa 4: Athena

### 4.1 Configurar output do Athena

1. Abrir **Athena → Settings**
2. Query result location: `s3://8mlet-tech-challenge-2/athena-results/`

### 4.2 Consultar os dados

Se o Glue Catalog estiver configurado corretamente, a tabela `b3_refined`
vai aparecer automaticamente no database `default`.

```sql
SELECT * FROM default.b3_refined LIMIT 10;
```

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

---

## Teste completo (ponta a ponta)

1. Rodar o script de ingestão:
   ```bash
   python3 fetch_b3_data.py
   ```
2. O upload no S3 (raw/) dispara a Lambda automaticamente
3. A Lambda inicia o Glue Job
4. O Glue Job transforma e salva em refined/
5. Os dados ficam disponíveis no Athena

---

## Estrutura final do bucket S3

```
8mlet-tech-challenge-2/
├── raw/
│   └── year=2026/month=03/day=22/
│       └── b3_raw_2026-03-22.parquet
├── refined/
│   └── trade_date=2026-03-21/ticker=PETR4/
│       └── part-00000-....parquet
├── scripts/
│   └── glue_etl_job.py
└── athena-results/
```
