# Tech Challenge - Fase 2

Pipeline de dados completo para extrair, processar e analisar dados de ações e índices da B3, utilizando AWS S3, Glue, Lambda e Athena.

## Integrantes do Grupo

| Nome | E-mail | Perfil Google Skills |
| :--- | :--- | :---: |
| **Doglas Parise** | [doglasparise@gmail.com](mailto:doglasparise@gmail.com) | [🔗 Skills Google](https://www.skills.google/public_profiles/c73ebebd-15ad-4883-97f3-02551573d9b9) |
| **Mariana Teixeira Dornelles Parise** | [m.dornelles19@gmail.com](mailto:m.dornelles19@gmail.com) | [🔗 Skills Google](https://www.skills.google/public_profiles/c71a2add-704b-450f-9eba-2ebb17f39191) |
| **Ricardo Gomes de Souza** | [ricardo_g_souza@yahoo.com](mailto:ricardo_g_souza@yahoo.com) | - |
| **Silvio José Meirelles** | [professorsilviomeireles@gmail.com](mailto:professorsilviomeireles@gmail.com) | - |

## Arquitetura

```
yfinance (Python) → S3 (raw/) → Lambda → Glue ETL → S3 (refined/) → Athena
```

| Componente | Serviço AWS | Descrição |
| :--- | :--- | :--- |
| Ingestão | Python + yfinance | Coleta dados diários de PETR4, VALE3 e IBOVESPA |
| Armazenamento bruto | S3 (`raw/`) | Parquet particionado por ano/mês/dia |
| Trigger | Lambda | Acionada por evento PUT no S3 |
| Transformação | Glue ETL | Renomeia, calcula e agrupa os dados |
| Armazenamento refinado | S3 (`refined/`) | Parquet particionado por data e ticker |
| Catalogação | Glue Catalog | Tabela `b3_refined` no database `default` |
| Consulta | Athena | Consultas SQL sobre os dados refinados |

## Pré-requisitos

- Python 3.9+
- [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/install-cliv2.html) configurado (`aws configure`)
- Conta AWS com acesso a S3, Lambda, Glue e Athena

## Configuração

1. Clone o repositório:
```bash
git clone <url-do-repositorio>
cd fiap-tech-challenge-fase-2
```

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Configure o acesso à AWS:
```bash
aws configure
# AWS Access Key ID: <sua-key>
# AWS Secret Access Key: <sua-secret>
# Default region name: sa-east-1
# Default output format: json
```

## Execução

### 1. Ingestão de dados (local)

```bash
python3 fetch_b3_data.py
```

O script coleta dados dos últimos 30 dias de PETR4, VALE3 e ^BVSP, salva em Parquet e faz upload para:
```
s3://8mlet-tech-challenge-2/raw/year=YYYY/month=MM/day=DD/b3_raw_YYYY-MM-DD.parquet
```

### 2. Pipeline automatizado (AWS)

Após o upload no S3, o pipeline roda automaticamente:

1. **S3** detecta o novo arquivo na pasta `raw/`
2. **Lambda** (`b3-trigger-glue`) é acionada pelo evento
3. **Glue Job** (`b3-etl-job`) executa as transformações
4. Dados refinados são salvos em `s3://.../refined/`
5. **Glue Catalog** cataloga a tabela automaticamente
6. Dados ficam disponíveis no **Athena**

### 3. Consulta via Athena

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

## Transformações do Glue Job

O job ETL aplica as 3 transformações obrigatórias:

### A. Agrupamento numérico
- Média dos preços de abertura e fechamento por ticker/data
- Preço máximo e mínimo do período
- Soma do volume negociado

### B. Renomear colunas
| Original | Renomeada |
| :--- | :--- |
| `Open` | `preco_abertura` |
| `Close` | `preco_fechamento` |
| `High` | `preco_maximo` |
| `Low` | `preco_minimo` |
| `Adj Close` | `preco_ajustado` |
| `Volume` | `volume` |

### C. Cálculos com data
- **Variação diária (%)**: diferença percentual do preço de fechamento em relação ao dia anterior
- **Média móvel de 7 dias**: média dos últimos 7 preços de fechamento

## Estrutura do Projeto

```
.
├── fetch_b3_data.py          # Script de ingestão (yfinance → S3)
├── glue_etl_job.py           # Script ETL do Glue (raw → refined)
├── lambda_trigger_glue.py    # Lambda que dispara o Glue Job
├── requirements.txt          # Dependências Python
├── .gitignore
└── docs/
    ├── SETUP_AWS.md          # Guia de configuração dos serviços AWS
    ├── ROTEIRO_VIDEO.md      # Roteiro para o vídeo de apresentação
    └── Tech Challenge Fase 2 - Machine Learning Avançado.pdf
```

## Estrutura do Bucket S3

```
8mlet-tech-challenge-2/
├── raw/
│   └── year=2026/month=03/day=22/
│       └── b3_raw_2026-03-22.parquet
├── refined/
│   └── trade_date=2026-03-21/ticker=PETR4/
│       └── part-00000-....snappy.parquet
├── scripts/
│   └── glue_etl_job.py
└── athena-results/
```

## Serviços AWS Utilizados

| Serviço | Recurso | Região |
| :--- | :--- | :--- |
| S3 | `8mlet-tech-challenge-2` | sa-east-1 |
| Lambda | `b3-trigger-glue` | sa-east-1 |
| Glue | `b3-etl-job` | sa-east-1 |
| Glue Catalog | database `default`, tabela `b3_refined` | sa-east-1 |
| Athena | Workgroup `primary` | sa-east-1 |

## Requisitos Atendidos

| # | Requisito | Status |
| :--- | :--- | :---: |
| 1 | Scrap de dados de ações/índices da B3 (granularidade diária) | ✅ |
| 2 | Dados brutos ingeridos no S3 em Parquet com partição diária | ✅ |
| 3 | Bucket S3 aciona Lambda que chama o Glue Job | ✅ |
| 4 | Lambda inicia o job Glue | ✅ |
| 5 | Glue Job com transformações (agrupamento, renomear, cálculo com data) | ✅ |
| 6 | Dados refinados em Parquet, particionados por data e ticker | ✅ |
| 7 | Glue cataloga no Glue Catalog e cria tabela | ✅ |
| 8 | Dados consultáveis via SQL no Athena | ✅ |

## Tecnologias

- **Python** — Linguagem principal
- **yfinance** — Coleta de dados da B3
- **Pandas / PyArrow** — Manipulação e serialização em Parquet
- **Boto3** — SDK AWS para Python
- **AWS S3** — Armazenamento de dados
- **AWS Lambda** — Trigger serverless
- **AWS Glue** — ETL com PySpark
- **AWS Athena** — Consultas SQL serverless
