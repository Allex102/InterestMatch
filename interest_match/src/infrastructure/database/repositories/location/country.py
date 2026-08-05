from __future__ import annotations

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from interest_match.src.application.interfaces.repositories.location import (
    CountryRepository,
    PhoneCodeRepository,
)
from interest_match.src.domain.models.location import Country, PhoneCode


class SQLAlchemyCountryRepository(CountryRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, country_id: UUID) -> Country | None:
        result = await self._session.execute(
            select(Country).where(Country.id == country_id)
        )
        return result.scalar_one_or_none()

    async def exist_by_id(self, country_id: UUID) -> bool:
        result = await self._session.execute(
            select(Country.id).where(Country.id == country_id).limit(1)
        )
        return result.scalar_one_or_none() is not None

    async def get_countries_by_active_status(self, is_active: bool) -> list[Country]:
        result = await self._session.execute(
            select(Country)
            .where(Country.is_active.is_(is_active))
            .order_by(Country.name)
        )
        return list(result.scalars().all())

    async def create(self, country: Country) -> Country:
        self._session.add(country)
        await self._session.flush()
        await self._session.refresh(country)
        return country

    async def update(self, country: Country):
        await self._session.flush()
        await self._session.refresh(country)
        return country

    async def deactivate(self, country_id: UUID) -> bool:
        result = await self._session.execute(
            update(Country)
            .where(Country.id == country_id, Country.is_active.is_(True))
            .values(is_active=False)
            .returning(Country.id)
        )
        await self._session.commit()
        return result.scalar_one_or_none() is not None


class SQLAlchemyPhoneCodeRepository(PhoneCodeRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, country_id: UUID):
        return await self._session.get(Country, country_id)

    async def get_phone_code_by_active_status(self, is_active: bool) -> list[PhoneCode]:
        result = await self._session.execute(
            select(PhoneCode).where(PhoneCode.is_active == is_active)
        )
        return list(result.scalars().all())

    async def create(self, phone_code: PhoneCode) -> PhoneCode:
        self._session.add(phone_code)
        await self._session.flush()
        await self._session.refresh(phone_code)
        return phone_code

    async def update(self, phone_code: PhoneCode) -> PhoneCode:
        self._session.add(phone_code)
        await self._session.flush()
        await self._session.refresh(phone_code)
        return phone_code

    async def get_by_code(self, code: str) -> PhoneCode | None:
        result = await self._session.execute(
            select(PhoneCode).where(PhoneCode.code == code)
        )
        return result.scalar_one_or_none()

    async def deactivate(self, phone_code_id: UUID) -> bool:
        result = await self._session.execute(
            update(PhoneCode)
            .where(PhoneCode.id == phone_code_id, PhoneCode.is_active.is_(True))
            .values(is_active=False)
            .returning(PhoneCode.id)
        )

        return result.scalar_one_or_none() is not None
