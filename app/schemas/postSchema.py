from datetime import datetime
from pydantic import BaseModel, Field
from typing import Literal

Category = Literal["CSS", "React", "Testing", "TypeScript", "Performance", "Career", "Entertainment", "JavaScript", "Python", "Other"]

from app.schemas.authorSchema import  AuthorRead


class PostCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    category: Category
    body: str = Field(..., min_length=1)
    author_id: int = Field(..., ge=1)
    cover_image: str | None = Field("https://picsum.photos/seed/1/800/400", max_length=255)
    author : AuthorRead| None = None

class PostRead(PostCreate):
    id: int
 
class PostPage(BaseModel):
    items: list[PostRead]
    total: int
    page: int
    page_size: int


class PostUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=100)
    category: Category | None = None
    body: str | None = Field(None, min_length=1)
    author_id: int | None = Field(None,ge=1,)
    cover_image: str | None = Field(None,max_length=255,)
