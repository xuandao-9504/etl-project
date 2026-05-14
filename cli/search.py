import logging
import pandas as pd

from sqlalchemy import create_engine
from sqlalchemy import text
from config.settings import connection_uri


# 1. ログ設定
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# 2. 利用可能なコイン一覧を取得
def get_available_coins(conn):

    query = text("""
        SELECT DISTINCT coin_id
        FROM crypto_etl_pipeline
        ORDER BY coin_id
    """)

    result = conn.execute(query).fetchall()

    return [row[0] for row in result]


# 3. 統計情報を取得
def run_statistics_query(conn, target_coin):

    base_query = """
        SELECT
            coin_id,

            ROUND(
                AVG(price_usd)::numeric,
                2
            ) AS avg_price,

            ROUND(
                MAX(price_usd)::numeric,
                2
            ) AS max_price,

            ROUND(
                MIN(price_usd)::numeric,
                2
            ) AS min_price,

            COUNT(*) AS total_scans

        FROM crypto_etl_pipeline
    """

    params = {}

# 4. 特定コインのみ検索
    if target_coin != "all":

        base_query += """
            WHERE coin_id = :coin_id
        """

        params["coin_id"] = target_coin

    base_query += """
        GROUP BY coin_id
        ORDER BY coin_id
    """

    query = text(base_query)

    return pd.read_sql(
        query,
        conn,
        params=params
    )


# 5. アプリケーション実行
def run_app():

    try:

        logging.info(
            "検索アプリケーションを開始します"
        )

# 6. DB接続
        engine = create_engine(connection_uri)

        with engine.connect() as conn:

# 7. コイン一覧取得
            coin_list = get_available_coins(conn)

# 8. データ存在確認
            if not coin_list:

                print(
                    "\nデータベースにデータが存在しません。"
                )

                return

# 9. 利用可能コイン表示
            print(
                "\n========== 利用可能なコイン一覧 =========="
            )

            print(", ".join(coin_list))

# 10. ユーザー入力
            target = input(
                "\nコイン名を入力してください "
                "（全件検索の場合は 'all' を入力）: "
            ).strip().lower()

# 11. 入力値チェック
            if target != "all" and target not in coin_list:

                print(
                    "\n無効なコイン名です。"
                )

                return

            logging.info(
                "統計データを取得しています"
            )

# 12. 統計情報取得
            df = run_statistics_query(
                conn,
                target
            )

# 13. データ存在確認
            if df.empty:

                print(
                    "\n対象データが存在しません。"
                )

                return

# 14. 結果表示
            print(
                "\n========== 統計情報 ==========\n"
            )

            print(
                df.to_string(index=False)
            )

            print(
                "\n=============================="
            )

            logging.info(
                "検索処理が完了しました"
            )

    except Exception as e:

        logging.error(
            f"検索アプリケーションでエラーが発生しました: {e}"
        )


if __name__ == "__main__":

    run_app()