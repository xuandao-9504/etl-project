import os

from dotenv import load_dotenv

# 1. .envファイルを読み込む
load_dotenv()

# 2. データベースの設定
DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": int(os.getenv("DB_PORT")),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME")
}

# 3. PostgreSQLの接続URIを作成する
connection_uri = (
    f"postgresql+psycopg2://"
    f"{DB_CONFIG['user']}:"
    f"{DB_CONFIG['password']}@"
    f"{DB_CONFIG['host']}:"
    f"{DB_CONFIG['port']}/"
    f"{DB_CONFIG['database']}"
    "?sslmode=require"
)

