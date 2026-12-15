
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import posts
from app.routers import categories
from app.routers import authors





  
app = FastAPI()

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

app.include_router(posts.router, prefix="/api", tags=["Posts"])
app.include_router(categories.router, prefix="/api", tags=["Categories"])
app.include_router(authors.router, prefix="/api", tags=["Authors"])




@app.get("/")
def welcome():
    return {"message": "hello world"}


