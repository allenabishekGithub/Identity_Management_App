from pydantic import BaseModel, Field
from typing import Optional

class UserCredentials(BaseModel):
    username: str = Field(..., min_length=1, max_length=50, description="Username for the account")
    password: str = Field(..., min_length=1, max_length=100, description="Password (plain text or bcrypt encoded starting with $2a$)")
    encrypt_password: Optional[bool] = Field(True, description="Whether to encrypt the password if it's plain text")

class UserResponse(BaseModel):
    message: str
    username: str
    status: str
    file_updated: str
    password_encrypted: bool

class UsersListResponse(BaseModel):
    users: list[str]
    total_users: int
    file_path: str

class FileContentsResponse(BaseModel):
    file_path: str
    contents: str

class PasswordTestRequest(BaseModel):
    plain_password: str
    hashed_password: str

class PasswordTestResponse(BaseModel):
    match: bool
    message: str