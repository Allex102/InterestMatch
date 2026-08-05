from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import date, datetime

from interest_match.src.domain.value_objects.user import (
    Gender,
    VerificationStatus,
)


class RegisterResponse(BaseModel):
    first_name: str
    last_name: str
    middle_name: str | None
    email: str
    phone_number: str
    verification_status: str

    model_config = ConfigDict(from_attributes=True)


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"

    model_config = ConfigDict(from_attributes=True)


class UserShortResponse(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    middle_name: str | None
    date_of_birth: date
    country_name: str
    city_name: str

    model_config = ConfigDict(from_attributes=True)


class UserProfileResponse(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    middle_name: str | None
    email: str
    phone_number: str
    country_name: str
    city_name: str
    date_of_birth: date
    verification_status: VerificationStatus
    gender: Gender
    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class UpdateUserResponse(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    middle_name: str | None = None
    email: str | None = None
    phone_number: str | None = None
    gender: Gender | None = None
    country_name: str | None = None
    city_name: str | None = None
    date_of_birth: date | None = None

    model_config = ConfigDict(from_attributes=True)
