from __future__ import annotations
from abc import ABC, abstractmethod
from uuid import UUID
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from interest_match.src.domain.models.location import City


class CityRepository(ABC):
    """City interface"""

    @abstractmethod
    async def get_by_id(self, city_id: UUID) -> City | None:
        pass

    @abstractmethod
    async def exists_by_id(self, city_id: UUID) -> bool:
        pass

    @abstractmethod
    async def get_cities_by_active_status(self, is_active: bool) -> list[City] | None:
        pass

    @abstractmethod
    async def get_by_country(self, country_id: UUID) -> list[City]:
        pass

    @abstractmethod
    async def search(self, query: str) -> list[City]:
        pass

    @abstractmethod
    async def create(self, city: City) -> City:
        pass

    @abstractmethod
    async def update(self, city: City) -> City:
        pass

    @abstractmethod
    async def deactivate(self, city_id: UUID) -> bool:
        pass
