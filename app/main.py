import psycopg2
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import settings
from app.routers import auth, pharmacy

app = FastAPI(title="Королевская Аптека Тайланд API")


@app.exception_handler(psycopg2.Error)
async def database_exception_handler(_request: Request, _exc: psycopg2.Error):
    return JSONResponse(
        status_code=500,
        content={"detail": "Внутренняя ошибка базы данных"},
    )


@app.get("/")
def root():
    return {
        "project": "Королевская Аптека Тайланд",
        "database": settings.db_name,
        "docs": "/docs",
    }


app.include_router(auth.router)
app.include_router(pharmacy.router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
