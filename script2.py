import sqlite3
from contextlib import closing

with closing(sqlite3.connect("library.db")) as conn:
    with conn:

            conn.execute("CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, author TEXT NOT NULL, year INTEGER NOT NULL, pages INTEGER NOT NULL)")

        books_data = [
            ("Космос", "Нурали", 1942, 400),
            ("Гарри Поттер", "Джоан Роулинг", 1997, 350),
            ("Дамионгр", "Онке", 2008, 80),
            ("Чайник", "Гагарин", 2009, 30),
            ("Мастер и Маргарита", "Осман, 1667, 400)
        ]
        conn.executemany("INSERT INTO books (title, author, year, pages) VALUES (?, ?, ?, ?)", books_data)

        print("Все книги:")
        rows = conn.execute("SELECT title, author, year FROM books").fetchall()
        for title, author, year in rows:
            print(f"{title} - {author}, {year}")
    print("-------Книги после 2000 года------")
    rows_after = conn.execute("SELECT title, year FROM books WHERE year > 2000 ORDER BY year DESC").fetchall()
    for title, year in rows_after:
        print(f"{title} {year}")

    conn.execute("UPDATE books SET pages = 500 WHERE title = 'Гарри Поттер'")
    conn.execute("DELETE FROM books WHERE title = 'Дамионгр'")

    count = conn.execute("SELECT COUNT(*) FROM books").fetchone()
    print(f"\nКниг в библиотеке: {count}")
