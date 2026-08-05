from zoneinfo import available_timezones
from dataclasses import dataclass
from functools import lru_cache

from interest_match.src.domain.exceptions import (
    InvalidTimezoneException,
    InvalidCoordinatesException,
)


@lru_cache
def get_available_timezones() -> frozenset[str]:
    return frozenset(available_timezones())


@dataclass(frozen=True, slots=True)
class Timezone:
    value: str

    def __post_init__(self):
        value = self.value.strip()

        if value not in get_available_timezones():
            raise InvalidTimezoneException(f"Unknown timezone: {value}")

        object.__setattr__(self, "value", value)


@dataclass(frozen=True, slots=True)
class Coordinates:
    latitude: float | None
    longitude: float | None

    def __post_init__(self):
        if (self.latitude is None) != (self.longitude is None):
            raise InvalidCoordinatesException(
                "Latitude and longitude must be specified together"
            )

        if self.latitude is not None:
            if not (-90 <= self.latitude <= 90):
                raise InvalidCoordinatesException(
                    f"Latitude must be between -90 and 90, got {self.latitude}"
                )

        if self.longitude is not None:
            if not (-180 <= self.longitude <= 180):
                raise InvalidCoordinatesException(
                    f"Longitude must be between -180 and 180, got {self.longitude}"
                )

    def __str__(self):
        if self.latitude is None or self.longitude is None:
            return "Coordinates(unknown)"
        return f"Coordinates({self.latitude}, {self.longitude})"
