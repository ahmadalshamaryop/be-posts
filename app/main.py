
  
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.database import SessionLocal, engine, Base
from fastapi.middleware.cors import CORSMiddleware
from app.core.seed import seed_database

from app.routers import categories, posts, users, auth
   

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
        
    yield  

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(categories.router, prefix="/api")
app.include_router(posts.router, prefix="/api")



@app.get("/")
def welcome() -> dict[str, str]:
    return {"message": "hello world"}

 