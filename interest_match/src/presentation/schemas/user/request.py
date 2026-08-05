from pydantic import BaseModel, Field
from uuid import UUID
from datetime import date

from interest_match.src.domain.value_objects.user import Gender


class RegisterRequest(BaseModel):
    first_name: str
    last_name: str
    middle_name: str | None = None
    email: str
    phone_number: str
    password: str
    gender: Gender
    country_id: UUID
    city_id: UUID
    date_of_birth: date


class LoginRequest(BaseModel):
    login: str = Field(description="Email or phone number")
    password: str


class LogoutRequest(BaseModel):
    refresh_token: str


class UpdateUserRequest(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    middle_name: str | None = None
    email: str | None = None
    phone_number: str | None = None
    gender: Gender | None = None
    country_id: UUID | None = None
    city_id: UUID | None = None
    date_of_birth: date | None = None
