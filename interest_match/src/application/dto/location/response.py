from dataclasses import dataclass
from uuid import UUID


@dataclass(slots=True)
class CityResponseDTO:
    id: UUID
    name: str
    country_id: UUID
    timezone: str
    latitude: float | None
    longitude: float | None
    is_active: bool


@dataclass(slots=True)
class PhoneCodeResponseDTO:
    id: UUID
    code: str
    is_active: bool


@dataclass(slots=True)
class CountryResponseDTO:
    id: UUID
    name: str
    phone_code: PhoneCodeResponseDTO
    is_active: bool
    cities: list[CityResponseDTO]
