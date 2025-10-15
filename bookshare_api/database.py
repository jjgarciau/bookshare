import os
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, Connection
from flask import g
from typing import Optional

_engine: Optional[Engine] = None

def init_engine(host: str, port: int, user: str, password: str, db: str):
    """Initialize global SQLAlchemy engine."""
    global _engine
    url = f"mysql+pymysql://{user}:{password}@{host}:{port}/{db}?charset=utf8mb4"
    _engine = create_engine(url, pool_pre_ping=True, pool_recycle=1800, future=True)

def get_conn() -> Connection:
    if _engine is None:
        raise RuntimeError("Engine not initialized. Call init_engine() first.")
    # store connection on flask global context
    if "db_conn" not in g:
        g.db_conn = _engine.connect()
    return g.db_conn

def db_session_middleware(resp=None):
    # After request: close connection if present
    from flask import request
    if request:
        conn = g.pop("db_conn", None)
        if conn is not None:
            conn.close()
    return resp
