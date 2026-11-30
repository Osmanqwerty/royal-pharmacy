import sqlite3
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()
DB = "games.db"

def get_connection():
    return sqlite3.connect(DB)

def create_table():
    conn = get_connection()
    conn.execute("""CREATE TABLE IF NOT EXISTS games (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, rating INTEGER)""")
    conn.commit()
    conn.close()

create_table()

class Game(BaseModel):
    name: str
    rating: int

@app.get("/games")
def get_games(min_rating: int = None):
    conn = get_connection()
    if min_rating is not None:
        rows = conn.execute(
            "SELECT id, name, rating FROM games WHERE rating >= ?", (min_rating,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT id, name, rating FROM games").fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "rating": r[2]} for r in rows]

@app.post("/games")
def add_game(game: Game):
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO games (name, rating) VALUES (?, ?)", (game.name, game.rating)
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"id": new_id, "name": game.name, "rating": game.rating}