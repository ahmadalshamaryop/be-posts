
  
from fastapi import FastAPI,Depends
from contextlib import asynccontextmanager
from app.core.database import SessionLocal
from fastapi.middleware.cors import CORSMiddleware
from app.core.seed import seed_database
from app.core.rate_limiter import rate_limit_router
  
from app.routers import categories, posts, users, auth
   

@asynccontextmanager
async def lifespan(app: FastAPI):
     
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

app.include_router(auth.router, prefix="/api", dependencies=[Depends(rate_limit_router)] )
app.include_router(users.router, prefix="/api", dependencies=[Depends(rate_limit_router)] )
app.include_router(categories.router, prefix="/api",dependencies=[Depends(rate_limit_router)])
app.include_router(posts.router, prefix="/api", dependencies=[Depends(rate_limit_router)])



@app.get("/")
def welcome() -> dict[str, str]:
    return {"message": "hello world"}

 