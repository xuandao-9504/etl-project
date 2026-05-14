#config.\__init__.py
from .settings import DB_CONFIG, connection_uri

__all__ = [
    "DB_CONFIG",
    "connection_uri"
]

