from __future__ import annotations

from sqlalchemy import select, update, exists
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from interest_match.src.application.interfaces.repositories.user import UserRepository
from interest_match.src.domain.models.user import User


class SQLAlchemyUserRepository(UserRepository):
    """User repository implementation with SQLAlchemy 2.0."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, user_id: UUID) -> User | None:
        result = await self._session.execute(
            select(User).where(User.id == user_id, User.is_active.is_(True))
        )
        return result.scalar_one_or_none()

    async def get_by_email_or_phone(self, login: str) -> User | None:
        result = await self._session.execute(
            select(User).where(
                ((User.email == login) | (User.phone_number == login)),
                User.is_active.is_(True),
            )
        )

        return result.scalar_one_or_none()

    async def exists_by_email(self, email: str) -> bool:
        result = await self._session.execute(
            select(exists().where(User.email == email))
        )
        return result.scalar_one_or_none() is not None

    async def exists_by_phone_number(self, phone_number: str) -> bool:
        result = await self._session.execute(
            select(User.id).where(User.phone_number == phone_number).limit(1)
        )
        return result.scalar_one_or_none() is not None

    async def get_users_by_active_status(self, is_active: bool) -> list[User]:
        result = await self._session.execute(
            select(User).where(User.is_active == is_active)
        )
        return list(result.scalars().all())

    async def create(self, user: User) -> User:
        self._session.add(user)
        await self._session.flush()
        await self._session.refresh(user)
        return user

    async def update(self, user: User) -> User:
        await self._session.flush()
        await self._session.refresh(user)

        return user

    async def deactivate(self, user_id: UUID) -> bool:
        result = await self._session.execute(
            update(User)
            .where(User.id == user_id, User.is_active.is_(True))
            .values(is_active=False)
            .returning(User.id)
        )

        await self._session.flush()

        return result.scalar_one_or_none() is not None
