from setuptools import setup, find_packages
from pathlib import Path

# 1. requirements.txt読み込み
requirements = Path(
    "requirements.txt"
).read_text().splitlines()

setup(
    name="crypto_etl_project",
    version="1.0.0",
    description="Crypto ETL Pipeline Project",
    packages=find_packages(),
    install_requires=requirements,
    python_requires=">=3.10",
    entry_points={
        'console_scripts': [

# 2. ETL実行
            "run-etl=etl.main:main",

# 3. 検索CLI
            'search-data=cli.search:main'
        ],
    },
)
