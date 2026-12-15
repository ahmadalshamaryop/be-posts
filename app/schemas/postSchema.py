from pydantic import AliasPath, BaseModel, ConfigDict, Field, model_validator

from app.schemas.authorSchema import AuthorRead


class PostCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=100)
    body: str = Field(min_length=1)
    author_id: int = Field(ge=1)
    cover_image: str | None = Field(
        default="https://picsum.photos/seed/1/800/400",
        max_length=500,
    )

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class PostRead(BaseModel):
    id: int
    title: str
    category: str = Field(validation_alias=AliasPath("category_record", "name"))
    body: str
    author_id: int
    cover_image: str | None
    author: "AuthorRead"

    model_config = ConfigDict(from_attributes=True)


class PostPage(BaseModel):
    items: list[PostRead]
    total: int
    page: int
    page_size: int


class PostUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    category: str | None = Field(default=None, min_length=1, max_length=100)
    body: str | None = Field(default=None, min_length=1)
    author_id: int | None = Field(default=None, ge=1)
    cover_image: str | None = Field(default=None, max_length=500)

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    @model_validator(mode="after")
    def reject_null_required_fields(self) -> "PostUpdate":
        nullable_fields = {"cover_image"}
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        for field_name in self.model_fields_set - nullable_fields:
            if getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self
