"""
Lambda Function — Tech Challenge Fase 2
Acionada por evento S3 (upload na pasta raw/).
Inicia o Glue Job de ETL.
"""

import boto3

GLUE_JOB_NAME = "b3-etl-job"
REGION_NAME = "sa-east-1"


def lambda_handler(event, context):
    s3_event = event["Records"][0]["s3"]
    bucket = s3_event["bucket"]["name"]
    key = s3_event["object"]["key"]

    print(f"Evento recebido: s3://{bucket}/{key}")

    if not key.startswith("raw/"):
        print("Arquivo fora da pasta raw/, ignorando.")
        return {"statusCode": 200, "body": "Ignorado — não é raw/"}

    glue = boto3.client("glue", region_name=REGION_NAME)

    response = glue.start_job_run(
        JobName=GLUE_JOB_NAME,
        Arguments={
            "--S3_INPUT_PATH": f"s3://{bucket}/{key}",
        },
    )

    run_id = response["JobRunId"]
    print(f"Glue job iniciado: {GLUE_JOB_NAME} (RunId: {run_id})")

    return {
        "statusCode": 200,
        "body": f"Glue job {GLUE_JOB_NAME} iniciado. RunId: {run_id}",
    }
