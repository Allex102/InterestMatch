from __future__ import annotations

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from uuid import UUID

from interest_match.src.application.interfaces.repositories.location import (
    CityRepository,
)
from interest_match.src.domain.models.location import City


class SQLAlchemyCityRepository(CityRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, city_id: UUID) -> City | None:
        result = await self._session.execute(
            select(City).options(selectinload(City.country)).where(City.id == city_id)
        )
        return result.scalar_one_or_none()

    async def exists_by_id(self, city_id: UUID) -> bool:
        result = await self._session.execute(
            select(City.id).where(City.id == city_id).limit(1)
        )
        return result.scalar_one_or_none() is not None

    async def get_cities_by_active_status(self, is_active: bool) -> list[City]:
        result = await self._session.execute(
            select(City).where(City.is_active == is_active)
        )
        return list(result.scalars().all())

    async def get_by_country(self, country_id: UUID) -> list[City]:
        result = await self._session.execute(
            select(City)
            .where(City.country_id == country_id, City.is_active.is_(True))
            .order_by(City.name)
        )
        return list(result.scalars().all())

    async def search(self, query: str) -> list[City]:
        result = await self._session.execute(
            select(City)
            .where(City.name.ilike(f"%{query}%"), City.is_active.is_(True))
            .order_by(City.name)
            .limit(20)
        )
        return list(result.scalars().all())

    async def create(self, city: City) -> City:
        self._session.add(city)
        await self._session.flush()
        await self._session.refresh(city)
        return city

    async def update(self, city: City) -> City:
        await self._session.flush()
        await self._session.refresh(city)

        return city

    async def deactivate(self, city_id: UUID) -> bool:
        result = await self._session.execute(
            update(City)
            .where(City.id == city_id, City.is_active.is_(True))
            .values(is_active=False)
            .returning(City.id)
        )
        await self._session.flush()
        return result.scalar_one_or_none() is not None
