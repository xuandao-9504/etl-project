import logging
import pandas as pd


# 暗号資産データ変換処理
def transform_crypto_data(raw_data):

    try:

        # DataFrame作成
        df = pd.DataFrame(raw_data)

        # 必要カラムのみ抽出
        df = df[[
            "id",
            "symbol",
            "current_price",
            "market_cap",
            "total_volume",
            "last_updated"
        ]]

        # カラム名変更
        df = df.rename(columns={
            "id": "coin_id",
            "current_price": "price_usd",
            "total_volume": "volume"
        })

        # coin_id文字列変換
        df["coin_id"] = df["coin_id"].astype(str)

        # symbol大文字変換
        df["symbol"] = (
            df["symbol"]
            .astype(str)
            .str.upper()
        )

        # 数値変換
        df["price_usd"] = pd.to_numeric(
            df["price_usd"],
            errors="coerce"
        )

        df["market_cap"] = pd.to_numeric(
            df["market_cap"],
            errors="coerce"
        )

        df["volume"] = pd.to_numeric(
            df["volume"],
            errors="coerce"
        )

        # 日時変換
        df["last_updated"] = pd.to_datetime(
            df["last_updated"],
            errors="coerce",
            utc=True
        )

        # 日付カラム作成
        df["date"] = df["last_updated"].dt.date

        # NULLデータ削除
        df = df.dropna()

        # 異常値除外
        df = df[
            (df["price_usd"] >= 0) &
            (df["market_cap"] >= 0) &
            (df["volume"] >= 0)
        ]

        # データ存在確認
        if df.empty:

            raise ValueError(
                "変換後の有効データが存在しません"
            )

        # インデックス再設定
        df = df.reset_index(drop=True)

        logging.info(
            f"{len(df)}件のデータ変換が完了しました"
        )

        return df

    except Exception as e:

        logging.error(
            f"データ変換処理でエラーが発生しました: {e}"
        )

        return None