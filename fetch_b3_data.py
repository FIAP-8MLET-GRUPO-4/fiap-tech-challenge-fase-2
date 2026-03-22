from datetime import datetime, timezone

import boto3
import pandas as pd
import yfinance as yf

BUCKET_NAME = "8mlet-tech-challenge-2"
REGION_NAME = "sa-east-1"
TICKERS = ["PETR4.SA", "VALE3.SA", "^BVSP"]

COLUMNS_ORDER = [
    "ticker", "trade_date", "Open", "High", "Low",
    "Close", "Adj Close", "Volume", "year", "month", "day",
]


def fetch_data():
    frames = []

    for ticker in TICKERS:
        print(f"Baixando dados de {ticker}...")
        df = yf.download(
            ticker,
            period="30d",
            interval="1d",
            auto_adjust=False,
            progress=False,
        )

        if df.empty:
            print(f"Nenhum dado encontrado para {ticker}")
            continue

        df = df.reset_index()

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = [col[0] if col[1] == "" else col[0] for col in df.columns]

        df["ticker"] = ticker.replace(".SA", "").replace("^", "")
        frames.append(df)

    if not frames:
        raise Exception("Nenhum dado retornado pelo yfinance.")

    final_df = pd.concat(frames, ignore_index=True)

    date_col = "Date" if "Date" in final_df.columns else "Datetime"
    final_df["trade_date"] = pd.to_datetime(final_df[date_col]).dt.strftime("%Y-%m-%d")
    final_df = final_df.drop(columns=[date_col])

    now = datetime.now(timezone.utc)
    final_df["year"] = now.strftime("%Y")
    final_df["month"] = now.strftime("%m")
    final_df["day"] = now.strftime("%d")

    final_df = final_df[[c for c in COLUMNS_ORDER if c in final_df.columns]]

    return final_df


def save_parquet(df, local_path):
    df.to_parquet(local_path, index=False)


def upload_to_s3(local_path, bucket_name, s3_key):
    s3 = boto3.client("s3", region_name=REGION_NAME)
    s3.upload_file(local_path, bucket_name, s3_key)


def main():
    df = fetch_data()

    now = datetime.now(timezone.utc)
    year = now.strftime("%Y")
    month = now.strftime("%m")
    day = now.strftime("%d")

    file_name = f"b3_raw_{year}-{month}-{day}.parquet"
    local_path = f"/tmp/{file_name}"
    s3_key = f"raw/year={year}/month={month}/day={day}/{file_name}"

    save_parquet(df, local_path)
    upload_to_s3(local_path, BUCKET_NAME, s3_key)

    print("\nUpload concluído com sucesso.")
    print(f"S3: s3://{BUCKET_NAME}/{s3_key}")
    print("\nPrévia dos dados:")
    print(df.head())


if __name__ == "__main__":
    main()
