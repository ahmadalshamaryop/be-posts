from pydantic import BaseModel, ConfigDict, Field, model_validator


class AuthorCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    role: str = Field(min_length=1, max_length=100)

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class AuthorUpdate(AuthorCreate):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    role: str | None = Field(default=None, min_length=1, max_length=100)

    @model_validator(mode="after")
    def require_update_fields(self) -> "AuthorUpdate":
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Author fields cannot be null")
        return self


class AuthorRead(AuthorCreate):
    id: int
    postsCount: int = 0

    model_config = ConfigDict(from_attributes=True, extra="forbid")


class AuthorPage(BaseModel):
    authors: list[AuthorRead]
  