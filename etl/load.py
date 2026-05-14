import logging

from sqlalchemy import create_engine
from sqlalchemy import MetaData
from sqlalchemy import Table
from sqlalchemy.dialects.postgresql import insert
from config.settings import connection_uri


# PostgreSQLへデータ保存
def load_to_postgres(
    df,
    table_name="crypto_etl_pipeline"
):

    try:

        logging.info(
            "PostgreSQLへのデータ保存を開始します"
        )

# DBエンジン作成
        engine = create_engine(connection_uri)

# メタデータ取得
        metadata = MetaData()

# テーブル情報取得
        table = Table(
            table_name,
            metadata,
            autoload_with=engine
        )

# DataFrame → dict変換
        records = df.to_dict(
            orient="records"
        )

# データ存在確認
        if not records:

            logging.warning(
                "保存対象データが存在しません"
            )

            return

# INSERT文作成
        stmt = insert(table).values(records)

# 更新対象カラム設定
        update_columns = {
            c.name: stmt.excluded[c.name]
            for c in table.columns
            if c.name not in [
                "id",
                "created_at",
                "coin_id",
                "last_updated"
            ]
        }

# UPSERT設定
        stmt = stmt.on_conflict_do_update(
            index_elements=[
                "coin_id",
                "last_updated"
            ],
            set_=update_columns
        )

# DB保存実行
        with engine.begin() as conn:

            conn.execute(stmt)

        logging.info(
            f"{len(records)}件のUPSERT処理が完了しました"
        )

    except Exception as e:

        logging.error(
            f"PostgreSQLへのデータ保存でエラーが発生しました: {e}"
        )

        raise