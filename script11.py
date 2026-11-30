from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

movies = [
    {"id": 1, "title": "Интерстеллар", "genre": "Фантастика", "rating": 9},
    {"id": 2, "title": "Тёмный рыцарь", "genre": "Боевик", "rating": 10},
    {"id": 3, "title": "Начало", "genre": "Фантастика", "rating": 9},
    {"id": 4, "title": "Побег из Шоушенка", "genre": "Драма", "rating": 10}
]

class Movie(BaseModel):
    title: str
    genre: str
    rating: int

@app.get("/movies")
def get_movies(genre: str = None):
    if genre:
        return [m for m in movies if m["genre"].lower() == genre.lower()]
    return movies


@app.get("/movies/{movie_id}")
def get_movie(movie_id: int):
    for movie in movies:
        if movie["id"] == movie_id:
            return movie
    raise HTTPException(status_code=404, detail="Movie not found")

@app.get("/movies/best")
def get_best_movie():
    if not movies:
        raise HTTPException(status_code=404, detail="No movies available")
    return max(movies, key=lambda x: x["rating"])

@app.post("/movies")
def add_movie(movie: Movie):
    new_movie = {
        "id": len(movies) + 1,
        "title": movie.title,
        "genre": movie.genre,
        "rating": movie.rating
    }
    movies.append(new_movie)
    return new_movie