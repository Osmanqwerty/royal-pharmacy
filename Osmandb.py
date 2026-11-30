import sqlite3
from contextlib import  closing

with closing(sqlite3.connect("library.db")) on conn:
 conn.execute("CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY, title TEXT, author TEXT, year INTEGER, pages INTEGER)")
 conn.execute("DELETE FROM books")
 books_data [
 ("Принц и нищий", "Марк Твен", 1999, 190);
 ("Айту шарага", "Светлана Балташевна", 2023, 66);
 ("Чайники", "Гагарин", 1899, 88);
 ("Космос", "Нурдаулет", 1995, 137);
 ("Сердцеедка", "Егор Крид", 2020, 222)
 ]

conn.execumany("INSERT INTO books (title, author, year, pages) VALUES (?, ?, ?, ?)",book_data)

 print(-------------------ВСЕ КНИГИ----------------------)
 rows = conn.execute("SELECT title, year FROM books").fetchall()

 print(-----------КНИГИ ПОСЛЕ 2000 ГОДА-------------)
