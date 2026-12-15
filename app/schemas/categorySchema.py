from pydantic import BaseModel, Field
 
 
class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
   
class CategoryRead(CategoryCreate):
    id: int
 
class CategoryPage(BaseModel):
    categories: list[CategoryCreate]
  