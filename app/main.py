
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import SessionLocal, engine
from app.core.seed import seed_database
from app.routers import authors, categories, posts


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    with SessionLocal() as db:
        seed_database(db)
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(authors.router, prefix="/api")
app.include_router(categories.router, prefix="/api")
app.include_router(posts.router, prefix="/api")


@app.get("/")
def welcome() -> dict[str, str]:
    return {"message": "hello world"}


