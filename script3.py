# This is a sample Python script.
import sqlite3
from contextlib import closing

with closing(sqlite3.connect("library.db")) as conn:
    with conn:
        conn.execute("""
                     CREATE TABLE IF NOT EXISTS books
                     (
                         id
                         INTEGER
                         PRIMARY
                         KEY
                         AUTOINCREMENT,
                         title
                         TEXT
                         NOT
                         NULL,
                         author
                         TEXT
                         NOT
                         NULL,
                         year
                         INTEGER
                         NOT
                         NULL,
                         pages
                         INTEGER
                         NOT
                         NULL
                     )
                     """)

        conn.execute("DELETE FROM books")

        books_data = [
            ("Путь Абая", "Мухтар Ауэзов", 1942, 400),
            ("Гарри Поттер", "Джоан Роулинг", 1997, 350)