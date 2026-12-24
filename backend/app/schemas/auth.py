from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    # The maximum keeps Argon2, which is slow on purpose, from hashing huge inputs.
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    # Not EmailStr: any email that doesn't belong to a user gets the same 401.
    email: str = Field(max_length=320)
    password: str = Field(max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
