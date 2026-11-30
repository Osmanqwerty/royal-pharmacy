import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="school",
    user="postgres",
    password="210609"
)
conn.autocommit = True

with conn:
    with conn.cursor() as cur:
        cur.execute(
            "CREATE TABLE IF NOT EXISTS workouts (id SERIAL PRIMARY KEY, day VARCHAR(20) NOT NULL, sport VARCHAR(50) NOT NULL, minutes INTEGER NOT NULL)")

        cur.execute("DELETE FROM workouts")

        workouts_data = [
            ("Понедельник", "бег", 30),
            ("Вторник", "футбол", 60),
            ("Среда", "плавание", 45),
            ("Четверг", "йога", 25),
            ("Пятница", "зал", 50)