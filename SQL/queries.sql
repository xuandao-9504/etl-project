-- =========================================
-- テーブル削除（必要な場合のみ実行）
-- =========================================
-- DROP TABLE IF EXISTS crypto-etl-pipeline;


-- =========================================
-- 暗号資産データ保存テーブル
-- =========================================
CREATE TABLE IF NOT EXISTS crypto_etl_pipeline (
    id BIGSERIAL PRIMARY KEY,

    coin_id TEXT NOT NULL,
    symbol TEXT NOT NULL,

    price_usd NUMERIC(18,8) NOT NULL,

    market_cap BIGINT NOT NULL,
    volume BIGINT NOT NULL,

    last_updated TIMESTAMP NOT NULL,
    date DATE NOT NULL,

    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT unique_coin_timestamp
        UNIQUE (coin_id, last_updated)
);


-- coin_id検索用インデックス
CREATE INDEX IF NOT EXISTS idx_crypto_coin_id
ON crypto_etl_pipeline (coin_id);


-- 日付検索用インデックス
CREATE INDEX IF NOT EXISTS idx_crypto_date
ON crypto_etl_pipeline (date);


-- 最新データ検索用インデックス
CREATE INDEX IF NOT EXISTS idx_crypto_last_updated
ON crypto_etl_pipeline (last_updated DESC);


-- =========================================
-- 暗号資産サマリー情報取得
-- =========================================
SELECT
    base.coin_id,
    base.symbol,

    latest.current_price,

    weekly.avg_week,

    monthly.avg_month

FROM (
    SELECT DISTINCT coin_id, symbol
    FROM crypto_etl_pipeline
) base

LEFT JOIN (
    SELECT DISTINCT ON (coin_id)
        coin_id,
        price_usd AS current_price
    FROM crypto_etl_pipeline
    ORDER BY coin_id, last_updated DESC
) latest
ON base.coin_id = latest.coin_id

LEFT JOIN (
    SELECT
        coin_id,
        ROUND(AVG(price_usd)::NUMERIC, 2) AS avg_week
    FROM crypto_etl_pipeline
    WHERE date >= CURRENT_DATE - INTERVAL '一週間'
    GROUP BY coin_id
) weekly
ON base.coin_id = weekly.coin_id

LEFT JOIN (
    SELECT
        coin_id,
        ROUND(AVG(price_usd)::NUMERIC, 2) AS avg_month
    FROM crypto_etl_pipeline
    WHERE date >= CURRENT_DATE - INTERVAL '一ヶ月'
    GROUP BY coin_id
) monthly
ON base.coin_id = monthly.coin_id

ORDER BY base.coin_id;