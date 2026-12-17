
  
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import categories, posts, users, auth
from app.services.usersService import create_user
from app.core.dependencies import get_db
from getpass import getpass


app = FastAPI()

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


# data = UserCreate(
#     name="ahmad alshamary",
#     username="kafkacs",
#     password="Ahmadalshamary",
# )

# db = next(get_db())
# create_user(db, data, role=Role.ADMIN, status=UserStatus.APPROVED)
# print("Admin created")
