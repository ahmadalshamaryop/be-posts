from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.core.enums import Role, UserStatus

NameStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
PasswordStr = Annotated[str, Field(min_length=8, max_length=100)]


class UserCreate(BaseModel):
    name: NameStr
    username: NameStr
    password: PasswordStr

    model_config = ConfigDict(extra="forbid")


class UserSelfUpdate(BaseModel):
    name: NameStr | None = None
    username: NameStr | None = None
    password: PasswordStr | None = None

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def require_update_fields(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        if any(getattr(self, f) is None for f in self.model_fields_set):
            raise ValueError("User fields cannot be null")
        
        return self


class UserUpdate(UserSelfUpdate):
    role: Role | None = None
    status: UserStatus | None = None


class UserRead(BaseModel):
    id: int
    name: str
    username: str
    role: Role
    status: UserStatus

    model_config = ConfigDict(from_attributes=True)


class UserPage(BaseModel):
    users: list[UserRead]

class LoginUser(BaseModel):
    username:str;
    password:str;    


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"