from dataclasses import dataclass
from datetime import date
from uuid import UUID

from interest_match.src.domain.value_objects.user import Gender


@dataclass(slots=True)
class RegisterUserRequestDTO:
    first_name: str
    last_name: str
    email: str
    phone_number: str
    password: str
    gender: Gender
    country_id: UUID
    city_id: UUID
    date_of_birth: date
    middle_name: str | None = None


@dataclass(slots=True)
class LoginRequestDTO:
    login: str
    password: str


@dataclass(slots=True)
class UpdateUserRequestDTO:
    first_name: str | None = None
    last_name: str | None = None
    middle_name: str | None = None
    email: str | None = None
    phone_number: str | None = None
    gender: Gender | None = None
    country_id: UUID | None = None
    city_id: UUID | None = None
    date_of_birth: date | None = None


@dataclass(slots=True)
class ChangePasswordRequestDTO:
    old_password: str
    new_password: str


@dataclass(slots=True)
class LogoutRequestDTO:
    refresh_token: str
