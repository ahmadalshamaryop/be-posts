from pydantic import BaseModel, Field
 
 
class AuthorCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    role: str = Field(..., min_length=1, max_length=100)
   
class AuthorRead(AuthorCreate):
    id: int
    
class AuthorPage(BaseModel):
    authors: list[AuthorRead]
  