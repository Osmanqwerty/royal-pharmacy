import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="postgres",
    user="postgres",
    password="postgres"
)
conn.autocommit = True

with conn:
    with conn.cursor() as cur:
        cur.execute(
            "CREATE TABLE IF NOT EXISTS expenses (id SERIAL PRIMARY KEY, day Text NOT NULL, item Text NOT NULL, amount INTEGER NOT NULL)")

        cur.execute("DELETE FROM")
        expenses_data = [
            ("Понедельник", "Баханди бургер", 3200),
            ("Вторник", "Абонимент", 8060),
            ("Среда", "Бритва", 4500),
            ("Четверг", "Коффе", 1000),
            ("Пятница", "Жвачка", 467)
        ]
        cur.executemany("INSERT INTO (day, item, amount) VALUES (%s, %s, %s)",)

        print("Мои расходы:")
        cur.execute("SELECT day, item, amount FROM expenses")
        for day, item, amount in cur.fetchall():
            print(f"{day}: {item} - {amount} тг")

        cur.execute("SELECT SUM(amount) FROM expenses")
        total = cur.fetchone()[0]
        print(f"\nВсего потрачено: {total} тг")

        print("\nРасходы больше 1000 тг:")
        cur.execute("SELECT item, amount FROM expenses WHERE amount > 1000 ORDER BY amount DESC")
        for item, amount in cur.fetchall():
            print(f"{item} {amount}")

        cur.execute("DELETE FROM expenses WHERE day = 'Вторник'")

        cur.execute("SELECT COUNT(*) FROM expenses")
        count = cur.fetchone()[0]
        print(f"\nОсталось записей: {count}")

        conn.close()