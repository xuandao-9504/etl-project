import logging
import argparse

from etl import (
    fetch_crypto_prices,
    transform_crypto_data,
    load_to_postgres
)

logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)


def run_etl(target_date=None):
    logging.info("ETL処理を開始します")
# 1. エキストラクト
    raw_data = fetch_crypto_prices()
    if raw_data is None:
        logging.error(
            "Extractフェーズで処理を停止しました"
        )
        return
    
# 2 . トランスフォーム
    df = transform_crypto_data(raw_data)
    if df is None or df.empty:
        logging.error(
            "Transformフェーズで処理を停止しました"
        )
        return
    
# 3. 日付フィルタ
    if target_date:
        df=df[
            df["date"].astype(str) == target_date
        ]
        if df.empty:
            logging.warning(
                f"{target_date}のデータが存在しません"
            )
            return
# 4. ロード
    load_to_postgres(df)
    logging.info(
        "ETL処理が完了しました"
    )
# 5. CLIエントリーポイント
def main():
    parser = argparse.ArgumentParser(
        description="暗号資産ETLパイプライン"
    )

    parser.add_argument(
        "--date",
        required=False,
        help="処理対象日付（例: 2026-05-09）"
    )

    args = parser.parse_args()

    run_etl(
        target_date=args.date
    )
if __name__ == "__main__":
   main()

