from __future__ import annotations

from datetime import datetime, timedelta
from sqlalchemy import select, update, or_, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from uuid import UUID

from interest_match.src.application.interfaces.repositories.user import (
    UserSessionRepository,
)
from interest_match.src.domain.models.user.session import UserSession


class SQLAlchemyUserSessionRepository(UserSessionRepository):
    """User session repository implementation with SQLAlchemy 2.0."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def create(self, session: UserSession) -> UserSession:
        self._session.add(session)
        await self._session.flush()
        await self._session.refresh(session)
        return session

    async def get_by_jti(self, jti: str) -> UserSession | None:
        result = await self._session.execute(
            select(UserSession)
            .options(selectinload(UserSession.user))
            .where(UserSession.jti == jti)
        )
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: UUID) -> list[UserSession]:
        result = await self._session.execute(
            select(UserSession).where(UserSession.user_id == user_id)
        )
        return list(result.scalars().all())

    async def revoke(self, jti: str) -> bool:
        result = await self._session.execute(
            update(UserSession)
            .where(
                UserSession.jti == jti,
                UserSession.revoked_at.is_(None),
            )
            .values(revoked_at=datetime.now())
            .returning(UserSession.id)
        )
        await self._session.flush()
        return result.scalar_one_or_none() is not None

    async def delete_expired(self, before: datetime) -> int:
        result = await self._session.execute(
            delete(UserSession)
            .where(
                or_(
                    UserSession.expires_at < before,
                    UserSession.revoked_at < before - timedelta(days=30),
                )
            )
            .returning(UserSession.id)
        )

        await self._session.flush()

        return len(result.scalars().all())

    async def delete_all_user_sessions(self, user_id: UUID) -> bool:
        result = await self._session.execute(
            delete(UserSession)
            .where(UserSession.user_id == user_id)
            .returning(UserSession.id)
        )

        await self._session.flush()

        deleted = result.scalars().all()

        return len(deleted) > 0
