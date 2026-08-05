from dataclasses import dataclass
from uuid import UUID
from datetime import datetime, date


from interest_match.src.domain.value_objects.user import VerificationStatus, Gender


@dataclass(slots=True)
class RegisterUserResponseDTO:
    id: UUID
    first_name: str
    last_name: str
    middle_name: str | None
    email: str
    phone_number: str
    verification_status: VerificationStatus


@dataclass(slots=True)
class LoginResponseDTO:
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"


@dataclass(slots=True)
class ChangePasswordResponseDTO:
    id: UUID
    status: bool


@dataclass(slots=True)
class UserShortResponseDTO:
    id: UUID
    first_name: str
    last_name: str
    middle_name: str | None
    date_of_birth: date
    country_name: str
    city_name: str


@dataclass(slots=True)
class UserResponseDTO(UserShortResponseDTO):
    verification_status: VerificationStatus
    gender: Gender
    created_at: datetime
    updated_at: datetime | None
    email: str
    phone_number: str


@dataclass(slots=True)
class UserFilterRequestDTO:
    country_id: UUID | None = None
    city_id: UUID | None = None
    gender: Gender | None = None
    verification_status: VerificationStatus | None = None
    is_active: bool | None = None


@dataclass(slots=True)
class UpdateUserResponseDTO:
    first_name: str | None = None
    last_name: str | None = None
    middle_name: str | None = None
    email: str | None = None
    phone_number: str | None = None
    gender: Gender | None = None
    country_name: str | None = None
    city_name: str | None = None
    date_of_birth: date | None = None
