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
            "CREATE TABLE IF NOT EXISTS sessions (id SERIAL PRIMARY KEY, movie Text NOT NULL, time Text NOT NULL, price INTEGER NOT NULL, seats INTEGER NOT NULL)")

        cur.execute("DELETE FROM sessions")


        import  psycopg2

        conn = psycopg2.connect(
            host ="localhost",
            port=5432,

        )

        sessions_data = [
            ("Бойцовский Клуб", "12:00", 8800, 40),
            ("Гологоломка 2", "14:30", 1401, 25),
            ("ыаыылар", "00:00", 999, 30),
            ("Майкл Джексон", "20:00", 1900, 15)
        ]
        cur.executemany("INSERT INTO sessions (movie, time, price, seats) VALUES (%s, %s, %s, %s)", sessions_data)

        print("Расписание:")
        cur.execute("SELECT time, movie, price, seats FROM sessions")
        for time, movie, price, seats in cur.fetchall():
            print(f"{time} {movie}  {price} тг, свободно мест: {seats}")

        print("\nБилеты дешевле 1601 тг:")
        cur.execute("SELECT movie, price FROM sessions WHERE price <= 1600")
        for movie, price in cur.fetchall():
            print(f"{movie} {price}")

        cur.execute("UPDATE sessions SET seats = seats - 3 WHERE movie = 'Гологоломка 2'")

        cur.execute("DELETE FROM sessions WHERE movie = 'Майкл Джексон'")

        cur.execute("SELECT SUM(seats) FROM sessions")
        total_seats = cur.fetchone()[0]
        print(f"\nВсего свободных мест: {total_seats}")

conn.close()