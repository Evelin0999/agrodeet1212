# app/main.py
from fastapi import FastAPI
from APP.database import Base, engine
from APP.routers import users, posts, comments, likes, favorites, reports
import os

# crea tablas
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AGRODEET API", version="0.2")

app.include_router(users.router)
app.include_router(posts.router)
app.include_router(comments.router)
app.include_router(likes.router)
app.include_router(favorites.router)
app.include_router(reports.router)

# servir estáticos (imágenes)
from fastapi.staticfiles import StaticFiles
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
uploads_dir = os.path.join(static_dir, "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def root():
    return {"message": "Bienvenido a AGRODEET API"}
