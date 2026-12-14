import os
from contextlib import contextmanager
from typing import Generator

import psycopg2
from psycopg2.extensions import connection as PgConnection
from psycopg2.extras import RealDictCursor

from app.config import settings

os.environ.setdefault("PGCLIENTENCODING", "UTF8")


def _decode_pg_error(exc: BaseException) -> str:
    pg_error = getattr(exc, "pgerror", None)
    if isinstance(pg_error, bytes):
        for enc in ("cp1251", "cp866", "utf-8"):
            try:
                return pg_error.decode(enc)
            except UnicodeDecodeError:
                continue
    return str(exc)


def connect_to_db(dict_cursor: bool = False) -> PgConnection:
    kwargs = dict(settings.db_config)
    if dict_cursor:
        kwargs["cursor_factory"] = RealDictCursor
    try:
        return psycopg2.connect(**kwargs, options="-c lc_messages=C")
    except UnicodeDecodeError as exc:
        raw_bytes = getattr(exc, "object", b"")
        decoded = ""
        if isinstance(raw_bytes, (bytes, bytearray)):
            for enc in ("cp1251", "cp866"):
                try:
                    decoded = bytes(raw_bytes).decode(enc, errors="replace")
                    break
                except Exception:
                    continue
        raise psycopg2.OperationalError(
            f"Ошибка подключения к PostgreSQL (декодировано): {decoded or exc}"
        ) from exc
    except psycopg2.Error as exc:
        raise psycopg2.OperationalError(_decode_pg_error(exc)) from exc


@contextmanager
def get_db_connection(dict_cursor: bool = False) -> Generator[PgConnection, None, None]:
    conn: PgConnection | None = None
    try:
        conn = connect_to_db(dict_cursor=dict_cursor)
        yield conn
        conn.commit()
    except Exception:
        if conn is not None and not conn.closed:
            try:
                conn.rollback()
            except psycopg2.Error:
                pass
        raise
    finally:
        if conn is not None and not conn.closed:
            try:
                conn.close()
            except psycopg2.Error:
                pass