from contextlib import contextmanager
from typing import Generator

import psycopg2
from psycopg2.extensions import connection as PgConnection
from psycopg2.extras import RealDictCursor

from app.config import settings


def connect_to_db(dict_cursor: bool = False) -> PgConnection:
    kwargs = dict(settings.db_config)
    if dict_cursor:
        kwargs["cursor_factory"] = RealDictCursor
    return psycopg2.connect(**kwargs)


@contextmanager
def get_db_connection(dict_cursor: bool = False) -> Generator[PgConnection, None, None]:
    conn = connect_to_db(dict_cursor=dict_cursor)
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
