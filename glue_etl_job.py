"""
Glue ETL Job — Tech Challenge Fase 2
Lê dados brutos (raw) do S3, aplica transformações e salva em refined/.

Transformações obrigatórias:
  A) Agrupamento numérico — média de preços e soma de volume por ticker/data
  B) Renomear colunas — Open → preco_abertura, Close → preco_fechamento
  C) Cálculo com data — variação diária (%) e média móvel de 7 dias
"""

import sys

from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from pyspark.sql import Window
from pyspark.sql import functions as F

args = getResolvedOptions(sys.argv, ["JOB_NAME"])

sc = SparkContext()
glue_context = GlueContext(sc)
spark = glue_context.spark_session
job = Job(glue_context)
job.init(args["JOB_NAME"], args)

BUCKET = "8mlet-tech-challenge-2"
RAW_PATH = f"s3://{BUCKET}/raw/"
REFINED_PATH = f"s3://{BUCKET}/refined/"
DATABASE_NAME = "default"
TABLE_NAME = "b3_refined"

# --- Leitura dos dados brutos ---
raw_df = spark.read.parquet(RAW_PATH)

# --- Transformação B: Renomear colunas ---
renamed_df = (
    raw_df
    .withColumnRenamed("Open", "preco_abertura")
    .withColumnRenamed("Close", "preco_fechamento")
    .withColumnRenamed("High", "preco_maximo")
    .withColumnRenamed("Low", "preco_minimo")
    .withColumnRenamed("Adj Close", "preco_ajustado")
    .withColumnRenamed("Volume", "volume")
)

# --- Transformação C: Cálculos com data ---
window_ticker = Window.partitionBy("ticker").orderBy("trade_date")
window_ma7 = Window.partitionBy("ticker").orderBy("trade_date").rowsBetween(-6, 0)

calc_df = (
    renamed_df
    .withColumn("trade_date", F.to_date(F.col("trade_date")))
    .withColumn(
        "preco_fechamento_anterior",
        F.lag("preco_fechamento", 1).over(window_ticker),
    )
    .withColumn(
        "variacao_diaria_pct",
        F.when(
            F.col("preco_fechamento_anterior").isNotNull(),
            F.round(
                ((F.col("preco_fechamento") - F.col("preco_fechamento_anterior"))
                 / F.col("preco_fechamento_anterior")) * 100,
                4,
            ),
        ),
    )
    .withColumn(
        "media_movel_7d",
        F.round(F.avg("preco_fechamento").over(window_ma7), 4),
    )
    .drop("preco_fechamento_anterior")
)

# --- Transformação A: Agrupamento numérico ---
agg_df = (
    calc_df
    .groupBy("ticker", "trade_date")
    .agg(
        F.round(F.avg("preco_abertura"), 4).alias("preco_abertura_medio"),
        F.round(F.avg("preco_fechamento"), 4).alias("preco_fechamento_medio"),
        F.round(F.max("preco_maximo"), 4).alias("preco_maximo"),
        F.round(F.min("preco_minimo"), 4).alias("preco_minimo"),
        F.sum("volume").alias("volume_total"),
        F.first("variacao_diaria_pct").alias("variacao_diaria_pct"),
        F.first("media_movel_7d").alias("media_movel_7d"),
    )
    .orderBy("ticker", "trade_date")
)

# --- Escrita na camada refined + Catalogação no Glue Catalog (Requisitos 6 e 7) ---
from awsglue.dynamicframe import DynamicFrame

refined_dynamic_frame = DynamicFrame.fromDF(agg_df, glue_context, "refined")

sink = glue_context.getSink(
    connection_type="s3",
    path=REFINED_PATH,
    enableUpdateCatalog=True,
    updateBehavior="UPDATE_IN_DATABASE",
    partitionKeys=["trade_date", "ticker"],
)
sink.setCatalogInfo(catalogDatabase=DATABASE_NAME, catalogTableName=TABLE_NAME)
sink.setFormat("glueparquet")
sink.writeFrame(refined_dynamic_frame)

job.commit()
print("Glue job concluído com sucesso.")
