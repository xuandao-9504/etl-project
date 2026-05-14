import requests
import logging
import time

# 1. CoinGecko APIのエンドポイント
API_URL = "https://api.coingecko.com/api/v3/coins/markets"

def fetch_crypto_prices(
        max_retries=3, retry_delay=5
    ):

# 2. APIパラメータを設定する
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": 10,
        "page": 1
    }

# 3. リクエスト失敗時にリトライする
    for attempt in range(1, max_retries +1 ):
        try:

# 4. APIリクエストの試行ログを出力
            logging.info(
                f"APIリクエスト試行 {attempt}"
            )

# 5. APIからデータを取得する
            response = requests.get(
                API_URL, 
                params=params, 
                timeout=10)

# 6. APIレスポンスを検証する
            response.raise_for_status()

# 7. レスポンスをJSON形式に変換する
            data = response.json()

# 8. 空レスポンスのチェック
            if not data:
                raise ValueError(
                    "APIから空のデータが返却されました"
                )
            
# 9. 抽出結果のログを出力する
            logging.info(
                f"APIから {len(data)} 件のレコードを取得しました"
            )
            return data

        except Exception as e:

# 10. APIエラーのログを出力する
            logging.warning(
                f"API試行 {attempt} 回目が失敗しました: {e}"
            )

# 11. リトライ前に待機する
            if attempt < max_retries:
                logging.info(
                    f"{retry_delay}秒後にリトライします..."
                    )
                time.sleep(retry_delay)

# 12. 最終的な失敗ログを出力する
            else:
                logging.error(
                    f"全てのリトライに失敗しました: {e}"
                )

# 13. 全リトライ失敗時はNoneを返す
    return None

