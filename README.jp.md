# Crypto ETL Pipeline

[English README](./README.md)

信頼性・モジュール性・冪等性（idempotency）を重視して設計された、暗号資産マーケットデータ向けの Production-style ETL パイプラインです。  
CoinGecko API からデータを取得し、データ品質チェック・変換処理を行った上で PostgreSQL に安全に保存します。

---

## Key Features

* 障害耐性を考慮した API データ取得
* Retry / Timeout 制御
* データ検証・正規化
* PostgreSQL UPSERT による冪等ロード
* モジュール化された ETL アーキテクチャ
* CLI ベースの分析機能
* 構造化ログ出力
* `.env` による設定管理

---

## Overview

本プロジェクトは、Python と PostgreSQL を用いて、Production-style な ETL パイプラインを構築することを目的としています。

CoinGecko API から暗号資産マーケットデータを取得し、pandas を利用してデータ変換・品質検証を行い、PostgreSQL に対して UPSERT を実行します。

以下のような実践的な Data Engineering の考え方を意識して設計しています。

* 関心の分離（Separation of Concerns）
* 障害耐性のあるデータ取得
* データ品質管理
* Transaction-safe なロード処理
* 分析しやすいデータ構造

---

## Architecture

```text
          ┌────────────────────┐
          │   CoinGecko API    │
          └─────────┬──────────┘
                    ↓
          ┌────────────────────┐
          │      Extract       │
          │ - API calls        │
          │ - Retry logic      │
          │ - Timeout handling │
          │ - Validation       │
          └─────────┬──────────┘
                    ↓
          ┌────────────────────┐
          │     Transform      │
          │ - Schema mapping   │
          │ - Type casting     │
          │ - Data cleaning    │
          │ - NULL handling    │
          └─────────┬──────────┘
                    ↓
          ┌────────────────────┐
          │        Load        │
          │ - PostgreSQL       │
          │ - UPSERT           │
          │ - Deduplication    │
          │ - Transaction-safe │
          └─────────┬──────────┘
                    ↓
          ┌────────────────────┐
          │     PostgreSQL     │
          └─────────┬──────────┘
                    ↓
          ┌────────────────────┐
          │      CLI Tool      │
          │   Analytics Layer  │
          └────────────────────┘
```

---

## Project Structure

```text
etl_project/
│
├── cli/
│   ├── __init__.py
│   └── search.py
│
├── config/
│   ├── __init__.py
│   └── settings.py
│
├── etl/
│   ├── __init__.py
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── main.py
│
├── sql/
│   └── queries.sql
│
├── logs/
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── setup.py
├── README.jp.md
└── README.md
```

---

## Data Pipeline

### 1. Extract Layer

データソース: CoinGecko API

主な責務:

* API 通信
* Retry 制御
* Timeout 制御
* 空レスポンス検証
* エラーログ出力

### 2. Transform Layer

主な責務:

* スキーマ正規化
* 型変換
* NULL 処理
* 不正データ除外
* Feature Engineering

主な変換内容:

* symbol の大文字統一
* price / volume の数値型変換
* Datetime parsing
* `date` カラム生成

### 3. Load Layer

主な責務:

* PostgreSQL への保存
* 冪等 UPSERT 処理
* 重複排除
* Transaction-safe な書き込み

複合キー:

```sql
(coin_id, last_updated)
```

UPSERT 戦略:

```sql
ON CONFLICT DO UPDATE
```

これにより:

* 安全な再実行
* 重複防止
* Incremental ingestion

を実現しています。

---

## Data Model

テーブル: `crypto_etl_pipeline`

| Column       | Description            |
| ------------ | ---------------------- |
| coin_id      | コイン識別子           |
| symbol       | ティッカーシンボル     |
| price_usd    | 現在価格               |
| market_cap   | 時価総額               |
| volume       | 取引量                 |
| last_updated | API 更新日時           |
| date         | 分析用日付カラム       |

---

## Tech Stack

| Layer     | Tools                  |
| --------- | ---------------------- |
| Extract   | requests               |
| Transform | pandas                 |
| Load      | SQLAlchemy, PostgreSQL |
| Config    | python-dotenv          |
| CLI       | argparse               |
| Packaging | setuptools             |

---

## Setup

### 1. ライブラリインストール

```bash
pip install -r requirements.txt
```

### 2. 環境変数設定

```env
DB_HOST=your_host
DB_PORT=5432
DB_NAME=your_database
DB_USER=your_user
DB_PASSWORD=your_password
```

---

## Usage

### ETL 実行

```bash
run-etl
```

### 特定日付のみ実行

```bash
run-etl --date 2026-05-09
```

### 分析 CLI 実行

```bash
search-data
```

---

## Sample CLI Output

```bash
$ search-data

========== Available Coins ==========
bitcoin, ethereum, solana

Enter coin name ('all' for all data): bitcoin

========== Statistics ==========

coin_id   avg_price   max_price   min_price   total_scans
bitcoin   103421.52   105210.31   101552.90   288

====================================
```

---

## Engineering Highlights

### Fault Tolerance

* API Retry 処理
* Timeout 制御
* エラー時の安全なログ出力

### Data Quality Enforcement

* NULL データ除外
* 不正数値データ除外
* スキーマ正規化
* Datetime validation

### Idempotency

* PostgreSQL UPSERT
* 再実行安全性
* 重複防止

### Separation of Concerns

* Extract / Transform / Load の分離
* `.env` による設定分離
* CLI と ETL の責務分離

### Observability

* 構造化ログ
* ステージ単位の実行追跡
* エラー可視化

---

## Design Decisions

### なぜ Spark ではなく pandas を使用したのか？

* データ量が比較的小規模
* インフラ負荷が低い
* 開発速度が速い
* シンプルな運用が可能

### なぜ INSERT ではなく UPSERT を使用したのか？

* 重複データ防止
* 安全な再実行
* 冪等 ETL 実現

### なぜ Batch Processing を採用したのか？

* API データ取得と相性が良い
* リアルタイム処理不要
* 運用複雑性を抑えられる

### なぜ Dashboard ではなく CLI を採用したのか？

* 軽量
* スクリプト連携しやすい
* Backend Engineering に集中できる

---

## Limitations

* オーケストレーション未実装
* 自動テスト未実装
* CoinGecko Free Tier の API 制限依存
* 小〜中規模データ向け設計
* モニタリング未実装
* Docker / CI/CD 未実装

---

## Future Improvements

* Apache Airflow 導入
* Docker 化
* 自動テスト追加
* Great Expectations 導入
* Prometheus / Grafana による監視
* PostgreSQL Partitioning
* Streamlit Dashboard
* CI/CD Pipeline 構築

---

## Author

DAO VAN XUAN