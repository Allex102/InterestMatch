from __future__ import annotations
from abc import ABC, abstractmethod
from uuid import UUID
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from interest_match.src.domain.models.location import Country, PhoneCode


class CountryRepository(ABC):
    """Country interface"""

    @abstractmethod
    async def get_by_id(self, country_id: UUID) -> Country | None:
        pass

    @abstractmethod
    async def exist_by_id(self, country_id: UUID) -> bool:
        pass

    @abstractmethod
    async def get_countries_by_active_status(
        self, is_active: bool
    ) -> list[Country] | None:
        pass

    @abstractmethod
    async def create(self, country: Country) -> Country:
        pass

    @abstractmethod
    async def update(self, country: Country) -> Country:
        pass

    @abstractmethod
    async def deactivate(self, country_id: UUID) -> bool:
        pass


class PhoneCodeRepository(ABC):
    """PhoneCode interface"""

    @abstractmethod
    async def get_by_id(self, phone_code_id: UUID) -> PhoneCode | None:
        pass

    @abstractmethod
    async def get_phone_code_by_active_status(
        self, is_active: bool
    ) -> list[PhoneCode] | None:
        pass

    @abstractmethod
    async def create(self, phone_code: PhoneCode) -> PhoneCode:
        pass

    @abstractmethod
    async def update(self, phone_code: PhoneCode) -> PhoneCode:
        pass

    @abstractmethod
    async def get_by_code(self, code: str) -> PhoneCode | None:
        pass

    @abstractmethod
    async def deactivate(self, phone_code_id: UUID) -> bool:
        pass
