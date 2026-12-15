from pydantic import BaseModel, Field, model_validator,ConfigDict


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)

 

class CategoryRead(CategoryCreate):
    id: int

    model_config = ConfigDict(from_attributes=True, extra="forbid")




class CategoryUpdate(CategoryCreate):
    name: str | None = Field(default=None, min_length=1, max_length=100)

    @model_validator(mode="after")
    def require_name(self) -> "CategoryUpdate":
        if self.name is None:
            raise ValueError("name cannot be null")
        return self


 