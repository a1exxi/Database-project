import os
from contextlib import contextmanager
from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/cinema",
)

pool = ConnectionPool(
    conninfo=DATABASE_URL,
    min_size=1,
    max_size=10,
    kwargs={"row_factory": dict_row, "autocommit": False},
    check=ConnectionPool.check_connection,
    open=False,
)


_pool_started = False


def init_pool():
    global _pool_started
    if not _pool_started:
        pool.open()
        _pool_started = True


def close_pool():
    global _pool_started
    if _pool_started:
        pool.close()
        _pool_started = False


@contextmanager
def get_conn():
    init_pool()
    with pool.connection() as conn:
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise


def fetch_all(sql, params=None):
    init_pool()
    with pool.connection() as conn:
        return conn.execute(sql, params if params else None).fetchall()


def fetch_one(sql, params=None):
    init_pool()
    with pool.connection() as conn:
        return conn.execute(sql, params if params else None).fetchone()


def execute(sql, params=None):
    with get_conn() as conn:
        cur = conn.execute(sql, params)
        if cur.description:
            return cur.fetchall()
        return cur.rowcount
