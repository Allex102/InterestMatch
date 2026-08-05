from dataclasses import dataclass
from uuid import UUID


@dataclass(slots=True)
class CreateCountryRequestDTO:
    name: str
    phone_code_id: UUID


@dataclass(slots=True)
class UpdateCountryRequestDTO:
    name: str | None = None
    phone_code_id: UUID | None = None


@dataclass(slots=True)
class DeactivateCountryRequestDTO:
    country_id: UUID


@dataclass(slots=True)
class CreatePhoneCodeRequestDTO:
    code: str


@dataclass(slots=True)
class UpdatePhoneCodeRequestDTO:
    code: str | None = None


@dataclass(slots=True)
class CreateCityRequestDTO:
    name: str
    country_id: UUID
    timezone: str | None = None
    latitude: float | None = None
    longitude: float | None = None


@dataclass(slots=True)
class UpdateCityRequestDTO:
    name: str | None = None
    country_id: UUID | None = None
    timezone: str | None = None
    latitude: float | None = None
    longitude: float | None = None
